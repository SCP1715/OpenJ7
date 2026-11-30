"""Проверки декларативного планировщика команд Keil µVision."""

import os
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from xml.etree import ElementTree as ET

from emu import _stage_project, create_batch_ini, create_ini, execute, snapshot_from_log


class EmulatorIniTests(unittest.TestCase):
    def _write_keil_project(self, path: Path, device: str, vendor: str) -> None:
        path.write_text(
            "<Project><Targets><Target><TargetName>Simulator</TargetName>"
            "<TargetOption><TargetCommonOption>"
            f"<Device>{device}</Device><Vendor>{vendor}</Vendor>"
            "<Cpu>IRAM(0-0xFF) CLOCK(12000000)</Cpu>"
            "</TargetCommonOption><DllOption>"
            "<SimDllName>old-sim.dll</SimDllName>"
            "<SimDlgDll>old-sim-dialog.dll</SimDlgDll>"
            "<SimDlgDllArguments>-p517A</SimDlgDllArguments>"
            "<TargetDllName>old-target.dll</TargetDllName>"
            "<TargetDlgDll>old-target-dialog.dll</TargetDlgDll>"
            "<TargetDlgDllArguments>-p517A</TargetDlgDllArguments>"
            "</DllOption><DebugOption><SimDlls>"
            "<InitializationFile />"
            "</SimDlls></DebugOption></TargetOption>"
            "</Target></Targets></Project>",
            encoding="utf-8",
        )

    def test_c509_l_staging_selects_the_c509_keil_model_only_in_copy(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            project = root / "simulator.uvproj"
            self._write_keil_project(project, "C509-L", "Infineon")
            original_text = project.read_text(encoding="utf-8")

            staged = _stage_project(project, root / "probe.ini", root / "work", "c509")

            staged_root = ET.parse(staged).getroot()
            target = staged_root.find(".//Target")
            self.assertIsNotNone(target)
            cpu = target.findtext("./TargetOption/TargetCommonOption/Cpu", default="")
            self.assertIn("MOD517DP", cpu.split())
            self.assertIn("MOD517AU", cpu.split())
            for tag in ("SimDllName", "TargetDllName"):
                self.assertEqual(
                    target.findtext(f"./TargetOption/DllOption/{tag}"), "S8051.DLL"
                )
            self.assertEqual(
                target.findtext("./TargetOption/DllOption/SimDlgDll"), "D500.DLL"
            )
            self.assertEqual(
                target.findtext("./TargetOption/DllOption/TargetDlgDll"), "T500.DLL"
            )
            self.assertEqual(
                target.findtext("./TargetOption/DllOption/SimDlgDllArguments"), "-p509"
            )
            self.assertEqual(
                target.findtext("./TargetOption/DllOption/TargetDlgDllArguments"), "-p509"
            )
            self.assertEqual(project.read_text(encoding="utf-8"), original_text)

    def test_non_c509_project_keeps_its_processor_and_dll_profile(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            project = root / "simulator.uvproj"
            self._write_keil_project(project, "C517A", "Infineon")

            staged = _stage_project(project, root / "probe.ini", root / "work", "other")

            staged_root = ET.parse(staged).getroot()
            target = staged_root.find(".//Target")
            self.assertIsNotNone(target)
            self.assertEqual(
                target.findtext("./TargetOption/TargetCommonOption/Cpu"),
                "IRAM(0-0xFF) CLOCK(12000000)",
            )
            self.assertEqual(
                target.findtext("./TargetOption/DllOption/SimDlgDllArguments"), "-p517A"
            )

    def test_analog_vtreg_inputs_are_written_before_execution(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            image = root / "reference.bin"
            image.write_bytes(bytes(0x10000))
            scenario = {
                "id": "analog-inputs",
                "set_vtreg": [
                    {"name": "AIN0", "value": 1.2},
                    {"name": "AIN4", "value": 5},
                ],
                "breakpoints": ["0x2130"],
                "snapshot": {"pc": True, "cycle": True, "sfr": [], "ram": []},
            }

            ini_path, _ = create_ini(scenario, image, root / "probe", None)
            commands = ini_path.read_text(encoding="utf-8").splitlines()

        self.assertLess(commands.index("RESET"), commands.index("AIN0 = 1.2"))
        self.assertLess(commands.index("AIN0 = 1.2"), commands.index("BS 0x2130"))
        self.assertIn("AIN4 = 5", commands)

    def test_analog_vtreg_rejects_unknown_names_and_out_of_range_values(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            image = root / "reference.bin"
            image.write_bytes(bytes(0x10000))

            for name, value in (("AIN8", 1.0), ("AIN0", 5.1), ("AIN1", float("nan"))):
                with self.subTest(name=name, value=value):
                    with self.assertRaises(ValueError):
                        create_ini(
                            {"set_vtreg": [{"name": name, "value": value}], "breakpoints": ["0x1000"]},
                            image,
                            root / "probe",
                            None,
                        )

    def test_seeded_interrupt_stimulus_runs_after_pc_and_state_seeds(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            image = root / "reference.bin"
            image.write_bytes(bytes(0x10000))
            scenario = {
                "id": "seeded-interrupt-order",
                "start_pc": "0xCB95",
                "set_ram": [{"space": "I", "address": "0x51", "bytes": [1]}],
                "inject_interrupt": [{
                    "name": "external-edge",
                    "at_cycle": 1,
                    "signal_expr": "PORT1 = 0xF7; twatch(1); PORT1 = 0xFF;",
                }],
                "breakpoints": ["0x006B"],
                "snapshot": {"pc": True, "cycle": True, "sfr": [], "ram": []},
            }

            ini_path, _ = create_ini(scenario, image, root / "probe", None)
            commands = ini_path.read_text(encoding="utf-8").splitlines()

        ram_seed = commands.index("EVAL _WBYTE(I:0x51,0x01)")
        pc_seed = commands.index("PC = 0xFF00CB95")
        signal_call = commands.index("OPENJ7_external_edge()")
        breakpoint = commands.index("BS 0x006B")
        run = commands.index("G")
        self.assertLess(ram_seed, pc_seed)
        self.assertLess(pc_seed, signal_call)
        self.assertLess(signal_call, breakpoint)
        self.assertLess(breakpoint, run)

    def test_reset_started_interrupt_stimulus_remains_after_state_seeds(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            image = root / "reference.bin"
            image.write_bytes(bytes(0x10000))
            scenario = {
                "id": "reset-interrupt-order",
                "set_ram": [{"space": "I", "address": "0x51", "bytes": [1]}],
                "inject_interrupt": [{
                    "name": "external-edge",
                    "at_cycle": 1,
                    "signal_expr": "PORT1 = 0xF7; twatch(1); PORT1 = 0xFF;",
                }],
                "breakpoints": ["0x006B"],
                "snapshot": {"pc": True, "cycle": True, "sfr": [], "ram": []},
            }

            ini_path, _ = create_ini(scenario, image, root / "probe", None)
            commands = ini_path.read_text(encoding="utf-8").splitlines()

        reset = commands.index("RESET")
        ram_seed = commands.index("EVAL _WBYTE(I:0x51,0x01)")
        signal_call = commands.index("OPENJ7_external_edge()")
        breakpoint = commands.index("BS 0x006B")
        self.assertLess(reset, ram_seed)
        self.assertLess(ram_seed, signal_call)
        self.assertLess(signal_call, breakpoint)

    def test_serial0_input_and_nonhalting_tracepoints_are_generated(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            image = root / "reference.bin"
            image.write_bytes(bytes(0x10000))
            scenario = {
                "id": "uart-trace",
                "serial0_input": {
                    "bytes": [0x84, 0x10, 0xF1],
                    "initial_delay": 10000000,
                    "gaps_after": [1000, 2000],
                },
                "tracepoints": [{
                    "id": "ct1-vector",
                    "address": "0x00DB",
                    "snapshot": {
                        "ram": [{"space": "I", "start": "0x78"}],
                    },
                }],
                "run_cycles": 50000,
                "snapshot": {"pc": True, "cycle": True, "sfr": [], "ram": []},
            }

            ini_path, _ = create_ini(scenario, image, root / "probe", None)
            commands = ini_path.read_text(encoding="utf-8").splitlines()

        self.assertIn("ASSIGN WIN <S0IN >S0OUT", commands)
        self.assertIn("S0TIME = 0", commands)
        self.assertIn("T 10000000", commands)
        initial_wait = commands.index("T 10000000")
        first_uart_byte = commands.index("S0IN = 0x84")
        self.assertLess(initial_wait, first_uart_byte)
        self.assertIn("T 1000", commands)
        self.assertIn("S0IN = 0x10", commands)
        self.assertIn("T 2000", commands)
        self.assertIn("S0IN = 0xF1", commands)
        trace_breakpoint = next(index for index, line in enumerate(commands) if line.startswith("BS 0x00DB,1,"))
        run = commands.index("G")
        self.assertLess(trace_breakpoint, run)
        self.assertLess(trace_breakpoint, first_uart_byte)
        self.assertLess(commands.index("S0IN = 0xF1"), commands.index("OPENJ7_RUN()"))
        self.assertIn("OPENJ7_TRACE ct1-vector", commands[trace_breakpoint])
        self.assertIn("_RBYTE(I:0x78)", commands[trace_breakpoint])
        self.assertIn("\\\\n", commands[trace_breakpoint])

    def test_tracepoint_parser_preserves_ordered_samples(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            log = Path(temporary) / "trace.log"
            log.write_text(
                "OPENJ7_TRACE ct1 PC=DB STATES=1234 I_0078=32\n"
                "OPENJ7_TRACE send-rpl PC=D1E8 STATES=1238 I_0078=33\n",
                encoding="ascii",
            )

            snapshot = snapshot_from_log(log)

        self.assertEqual(
            snapshot["tracepoints"],
            [
                {"id": "ct1", "values": {"PC": 0xDB, "STATES": 0x1234, "I_0078": 0x32}},
                {"id": "send-rpl", "values": {"PC": 0xD1E8, "STATES": 0x1238, "I_0078": 0x33}},
            ],
        )
        self.assertTrue(snapshot["snapshot_complete"])

    def test_serial0_rejects_malformed_timing_and_bytes(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            image = root / "reference.bin"
            image.write_bytes(bytes(0x10000))
            invalid = [
                {"bytes": [0x84], "gaps_after": [100]},
                {"bytes": [0x100], "gaps_after": []},
                {"bytes": [0x84, 0x10], "gaps_after": [0]},
            ]

            for stimulus in invalid:
                with self.subTest(stimulus=stimulus):
                    with self.assertRaises(ValueError):
                        create_ini(
                            {"serial0_input": stimulus, "run_cycles": 100},
                            image,
                            root / "probe",
                            None,
                        )

    def test_cli_paths_are_absolute_when_work_directory_is_relative(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            image = root / "reference.bin"
            image.write_bytes(bytes(0x10000))
            project = root / "simulator.uvproj"
            project.write_text(
                '<Project><Targets><Target><TargetName>Simulator</TargetName>'
                '<TargetOption><DebugOption><SimDlls><InitializationFile>'
                '</InitializationFile></SimDlls></DebugOption></TargetOption>'
                '</Target></Targets></Project>',
                encoding="utf-8",
            )
            uv4 = root / "UV4.exe"
            uv4.write_bytes(b"")
            relative_work_dir = Path(os.path.relpath(root / "work", Path.cwd()))
            scenario = {
                "id": "relative-paths",
                "breakpoints": ["0x0100"],
                "snapshot": {"pc": True, "cycle": True, "ram": [], "sfr": []},
            }

            with patch(
                "emu.subprocess.run",
                return_value=SimpleNamespace(returncode=0, stdout="", stderr=""),
            ) as run_mock:
                result = execute(
                    image, scenario, project, uv4, relative_work_dir, None, 30
                )

        command = run_mock.call_args.args[0]
        self.assertEqual(run_mock.call_args.kwargs["cwd"], str((root / "work").resolve()))
        self.assertEqual(Path(command[3]), Path(result["staged_project"]).resolve())
        self.assertTrue(Path(command[3]).is_absolute())

    def test_bounded_run_cycles_can_end_without_breakpoint(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            image = root / "reference.bin"
            image.write_bytes(bytes(0x10000))
            project = root / "simulator.uvproj"
            self._write_keil_project(project, "C517A", "Infineon")
            uv4 = root / "UV4.exe"
            uv4.write_bytes(b"")
            scenario = {
                "id": "bounded-run",
                "run_cycles": 100,
                "snapshot": {"pc": True, "cycle": True, "sfr": [], "ram": []},
            }

            with patch(
                "emu.subprocess.run",
                return_value=SimpleNamespace(returncode=0, stdout="", stderr=""),
            ) as run_mock:
                execute(image, scenario, project, uv4, root / "work", None, 30)

            ini_path = next((root / "work").glob("*.ini"))
            commands = ini_path.read_text(encoding="utf-8").splitlines()

        self.assertIn("SIGNAL void OPENJ7_RUN(void) {", commands)
        self.assertIn("  twatch(100);", commands)
        self.assertIn("  _break_ = 1;", commands)
        self.assertIn("OPENJ7_RUN()", commands)
        self.assertFalse(any(command.startswith("BS ") for command in commands))
        self.assertEqual(commands.count("G"), 1)
        self.assertLess(commands.index("OPENJ7_RUN()"), commands.index("G"))
        self.assertEqual(run_mock.call_args.args[0][1], "-j0")

    def test_batch_ini_reuses_one_headless_session_for_independent_branches(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            image = root / "reference.bin"
            image.write_bytes(bytes(0x10000))
            scenarios = [
                {
                    "id": "taken-first",
                    "start_pc": "0x1000",
                    "set_ram": [{"space": "D", "address": "0x20", "bytes": [1]}],
                    "breakpoints": ["0x1002"],
                    "snapshot": {"pc": True, "cycle": True, "sfr": [], "ram": []},
                },
                {
                    "id": "single-step-loop",
                    "start_pc": "0x2000",
                    "single_step": 1,
                    "breakpoints": [],
                    "snapshot": {"pc": True, "cycle": True, "sfr": []},
                },
            ]

            ini_path, _, checkpoints = create_batch_ini(
                scenarios, image, root / "batch", None
            )
            commands = ini_path.read_text(encoding="utf-8").splitlines()

        self.assertEqual(len(checkpoints), 2)
        self.assertEqual(sum(command.startswith("LOAD ") for command in commands), 2)
        self.assertEqual(commands.count("RESET"), 2)
        self.assertEqual(commands.count("G"), 1)
        self.assertIn("BK *", commands)
        self.assertIn("T 1", commands)
        self.assertTrue(any(checkpoints["taken-first"] in command for command in commands))
        self.assertTrue(any(checkpoints["single-step-loop"] in command for command in commands))

    def test_single_step_probe_does_not_set_breakpoint_at_initial_pc(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            image = root / "reference.bin"
            image.write_bytes(bytes(0x10000))
            scenario = {
                "id": "self-loop",
                "start_pc": "0x0852",
                "single_step": 1,
                "set_ram": [{"space": "D", "address": "0xD8", "bytes": [16]}],
                "breakpoints": [],
                "snapshot": {"pc": True, "cycle": True, "sfr": [], "ram": []},
            }

            ini_path, _ = create_ini(scenario, image, root / "probe", None)
            commands = ini_path.read_text(encoding="utf-8").splitlines()

            self.assertIn("T 1", commands)
            self.assertNotIn("G", commands)
            self.assertFalse(any(command.startswith("BS ") for command in commands))
            self.assertLess(commands.index("PC = 0xFF000852"), commands.index("EVAL _WBYTE(D:0xD8,0x10)"))
            self.assertLess(commands.index("EVAL _WBYTE(D:0xD8,0x10)"), commands.index("T 1"))

    def test_checkpoint_sequence_repeats_a_breakpoint_in_one_session(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            image = root / "reference.bin"
            image.write_bytes(bytes(0x10000))
            scenario = {
                "id": "repeat-entry",
                "checkpoint_sequence": [
                    {"id": "entry", "breakpoint": "0x061D", "repeat": 2},
                    {"id": "publish", "breakpoint": "0x064F"},
                ],
                "snapshot": {"pc": True, "cycle": True, "ram": [{"space": "I", "start": "0x46"}]},
            }

            ini_path, _ = create_ini(scenario, image, root / "probe", None)
            commands = ini_path.read_text(encoding="utf-8").splitlines()

            self.assertEqual([line for line in commands if line.startswith("BS ")], ["BS 0x061D", "BS 0x064F"])
            self.assertEqual(commands.count("G"), 3)
            self.assertEqual(sum("OPENJ7_CHECKPOINT entry-" in line for line in commands), 2)
            self.assertEqual(sum("OPENJ7_CHECKPOINT publish" in line for line in commands), 1)

    def test_checkpoint_actions_run_after_snapshot_before_continuing(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            image = root / "reference.bin"
            image.write_bytes(bytes(0x10000))
            scenario = {
                "id": "checkpoint-write",
                "checkpoint_sequence": [
                    {
                        "id": "before-marker-read",
                        "breakpoint": "0x1951",
                        "actions_after_snapshot": {
                            "set_ram": [{
                                "space": "X",
                                "address": "0xF8C2",
                                "bytes": [0x55],
                            }],
                        },
                    },
                    {"id": "after-marker-read", "breakpoint": "0x1957"},
                ],
                "snapshot": {"pc": True, "cycle": True, "ram": [], "sfr": []},
            }

            ini_path, _ = create_ini(scenario, image, root / "probe", None)
            commands = ini_path.read_text(encoding="utf-8").splitlines()

        first_run = commands.index("G")
        snapshot_end = commands.index('printf("OPENJ7_SNAPSHOT_END\\n");')
        injected_write = commands.index("EVAL _WBYTE(X:0xF8C2,0x55)")
        next_run = commands.index("G", first_run + 1)
        self.assertLess(first_run, snapshot_end)
        self.assertLess(snapshot_end, injected_write)
        self.assertLess(injected_write, next_run)

    def test_checkpoint_can_clear_current_breakpoint_before_continuing(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            image = root / "reference.bin"
            image.write_bytes(bytes(0x10000))
            scenario = {
                "id": "clear-recurring-interrupt-breakpoint",
                "checkpoint_sequence": [
                    {
                        "id": "timer-isr-write",
                        "breakpoint": "0x064F",
                        "actions_after_snapshot": {"clear_current_breakpoint": True},
                    },
                    {"id": "foreground-consumer", "breakpoint": "0x2130"},
                ],
                "snapshot": {"pc": True, "cycle": True, "ram": [], "sfr": []},
            }

            ini_path, _ = create_ini(scenario, image, root / "probe", None)
            commands = ini_path.read_text(encoding="utf-8").splitlines()

        first_run = commands.index("G")
        snapshot_end = commands.index('printf("OPENJ7_SNAPSHOT_END\\n");')
        clear_breakpoint = commands.index("BK 0")
        second_run = commands.index("G", first_run + 1)
        self.assertLess(first_run, snapshot_end)
        self.assertLess(snapshot_end, clear_breakpoint)
        self.assertLess(clear_breakpoint, second_run)
        self.assertEqual(
            [line for line in commands if line.startswith("BS ")],
            ["BS 0x064F", "BS 0x2130"],
        )

    def test_checkpoint_cannot_clear_breakpoint_alongside_reset(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            image = root / "reference.bin"
            image.write_bytes(bytes(0x10000))
            scenario = {
                "checkpoint_sequence": [
                    {
                        "id": "reset",
                        "breakpoint": "0x0100",
                        "actions_after_snapshot": {
                            "reset": True,
                            "clear_current_breakpoint": True,
                        },
                    },
                    {"id": "after-reset", "breakpoint": "0x0200"},
                ],
            }

            with self.assertRaisesRegex(ValueError, "нельзя совмещать"):
                create_ini(scenario, image, root / "probe", None)

    def test_checkpoint_reset_rebinds_only_the_following_breakpoints(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            image = root / "reference.bin"
            image.write_bytes(bytes(0x10000))
            scenario = {
                "id": "warm-reset-sequence",
                "checkpoint_sequence": [
                    {
                        "id": "marker-published",
                        "breakpoint": "0x2105",
                        "actions_after_snapshot": {"reset": True},
                    },
                    {"id": "after-reset", "breakpoint": "0x1951"},
                    {"id": "marker-branch", "breakpoint": "0x1957"},
                ],
                "snapshot": {"pc": True, "cycle": True, "ram": [], "sfr": []},
            }

            ini_path, _ = create_ini(scenario, image, root / "probe", None)
            commands = ini_path.read_text(encoding="utf-8").splitlines()

        first_run = commands.index("G")
        first_reset = commands.index("RESET", first_run)
        clear_breakpoints = commands.index("BK *", first_reset)
        second_run = commands.index("G", first_run + 1)
        self.assertEqual(
            [line for line in commands if line.startswith("BS ")],
            ["BS 0x2105", "BS 0x1951", "BS 0x1957"],
        )
        self.assertLess(first_run, first_reset)
        self.assertLess(first_reset, clear_breakpoints)
        self.assertLess(clear_breakpoints, commands.index("BS 0x1951"))
        self.assertLess(commands.index("BS 0x1957"), second_run)
        self.assertEqual(commands.count("RESET"), 2)

    def test_checkpoint_reset_rejects_combined_state_seed(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            image = root / "reference.bin"
            image.write_bytes(bytes(0x10000))
            scenario = {
                "checkpoint_sequence": [
                    {
                        "id": "reset",
                        "breakpoint": "0x0100",
                        "actions_after_snapshot": {
                            "reset": True,
                            "set_ram": [{"space": "I", "address": "0x00", "bytes": [1]}],
                        },
                    },
                    {"id": "after-reset", "breakpoint": "0x0200"},
                ],
            }

            with self.assertRaisesRegex(ValueError, "нельзя совмещать"):
                create_ini(scenario, image, root / "probe", None)

    def test_final_checkpoint_cannot_have_unobserved_action(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            image = root / "reference.bin"
            image.write_bytes(bytes(0x10000))
            scenario = {
                "checkpoint_sequence": [{
                    "id": "last",
                    "breakpoint": "0x0100",
                    "actions_after_snapshot": {"set_ram": []},
                }],
                "snapshot": {"pc": True, "cycle": True, "ram": [], "sfr": []},
            }

            with self.assertRaisesRegex(ValueError, "последний checkpoint"):
                create_ini(scenario, image, root / "probe", None)

    def test_snapshot_parser_keeps_each_checkpoint_state(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            log = Path(temporary) / "probe.log"
            log.write_text(
                'printf("OPENJ7_CHECKPOINT entry-01\\n");\n'
                "OPENJ7_CHECKPOINT entry-01\nOPENJ7_VALUE PC=FF00061D\n"
                "OPENJ7_VALUE CYCLE=100\nprintf(\"OPENJ7_CHECKPOINT entry-02\\n\");\n"
                "OPENJ7_CHECKPOINT entry-02\nOPENJ7_VALUE PC=FF00061D\nOPENJ7_VALUE CYCLE=145\n",
                encoding="ascii",
            )

            snapshot = snapshot_from_log(log)

            self.assertTrue(snapshot["snapshot_complete"])
            self.assertEqual(snapshot["values"]["CYCLE"], 0x145)
            self.assertEqual([item["id"] for item in snapshot["checkpoints"]], ["entry-01", "entry-02"])
            self.assertEqual(snapshot["checkpoints"][0]["values"]["CYCLE"], 0x100)


if __name__ == "__main__":
    unittest.main()
