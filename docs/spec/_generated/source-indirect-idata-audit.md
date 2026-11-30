# Косвенные RAM-операнды: source-level address crosswalk

> Source census, not a runtime/lifetime proof. `MOVX @Ri` is XDATA, not IDATA.

Файлов: 22; operand sites: 122; IDATA: 122; XDATA: 0; local literal: 87; reviewed flow: 35; unresolved: 0.
IDATA target ranges overlapping initial stack window `0xC4..0xFF`: 1 site(s): j7es.asm:4665.

| Файл:строка | Операция / pointer | R/W | Пространство | Target | Основание / граница |
|---|---|---|---|---|---|
| `j7es.asm:874` | `mov @R0,RAM_40` / `R0` | `write` | `IDATA` | `0x90` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es.asm:902` | `mov A,@R0` / `R0` | `read` | `IDATA` | `0x80..0x8F` | RAM_40 is startup-bounded to 0..3; RAM_43 copies it; the transform selects four 4-byte groups; source-derived |
| `j7es.asm:915` | `mov RAM_11,@R0` / `R0` | `read` | `IDATA` | `0x80..0x8F` | RAM_40 is startup-bounded to 0..3; RAM_43 copies it; the transform selects four 4-byte groups; source-derived |
| `j7es.asm:917` | `mov A,@R0` / `R0` | `read` | `IDATA` | `0x80..0x8F` | RAM_40 is startup-bounded to 0..3; RAM_43 copies it; the transform selects four 4-byte groups; source-derived |
| `j7es.asm:930` | `mov RAM_13,@R0` / `R0` | `read` | `IDATA` | `0x80..0x8F` | RAM_40 is startup-bounded to 0..3; RAM_43 copies it; the transform selects four 4-byte groups; source-derived |
| `j7es.asm:935` | `mov A,@R0` / `R0` | `read` | `IDATA` | `0x80..0x8F` | RAM_40 is startup-bounded to 0..3; RAM_43 copies it; the transform selects four 4-byte groups; source-derived |
| `j7es.asm:948` | `mov RAM_15,@R0` / `R0` | `read` | `IDATA` | `0x80..0x8F` | RAM_40 is startup-bounded to 0..3; RAM_43 copies it; the transform selects four 4-byte groups; source-derived |
| `j7es.asm:950` | `mov A,@R0` / `R0` | `read` | `IDATA` | `0x80..0x8F` | RAM_40 is startup-bounded to 0..3; RAM_43 copies it; the transform selects four 4-byte groups; source-derived |
| `j7es.asm:963` | `mov RAM_17,@R0` / `R0` | `read` | `IDATA` | `0x80..0x8F` | RAM_40 is startup-bounded to 0..3; RAM_43 copies it; the transform selects four 4-byte groups; source-derived |
| `j7es.asm:1074` | `cjne @R1,#3,code_45C` / `R1` | `read` | `IDATA` | `0x90` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es.asm:1086` | `cjne @R1,#1,code_48B` / `R1` | `read` | `IDATA` | `0x90` | both branch targets retain the immediately preceding R1=0x90; source-derived |
| `j7es.asm:1217` | `cjne @R1,#0,code_524` / `R1` | `read` | `IDATA` | `0x90` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es.asm:1229` | `cjne @R1,#2,code_553` / `R1` | `read` | `IDATA` | `0x90` | both branch targets retain the immediately preceding R1=0x90; source-derived |
| `j7es.asm:1390` | `inc @R0` / `R0` | `read-write` | `IDATA` | `0x92` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es.asm:1391` | `mov A,@R0` / `R0` | `read` | `IDATA` | `0x92` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es.asm:1395` | `mov S0RELL,@R0` / `R0` | `read` | `IDATA` | `0xA8` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es.asm:1397` | `mov @R0,#0` / `R0` | `write` | `IDATA` | `0x91` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es.asm:1403` | `mov A,@R0` / `R0` | `read` | `IDATA` | `0x92` | conditional branch from the R0=0x92 read reaches the dereference without rewriting R0; source-derived |
| `j7es.asm:1417` | `mov @R0,A` / `R0` | `write` | `IDATA` | `0x91` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es.asm:1806` | `inc @R0` / `R0` | `read-write` | `IDATA` | `0xC0` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es.asm:1808` | `inc @R0` / `R0` | `read-write` | `IDATA` | `0xC1` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es.asm:1810` | `inc @R0` / `R0` | `read-write` | `IDATA` | `0xC2` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es.asm:1904` | `mov @R0,RAM_A` / `R0` | `write` | `IDATA` | `0xA0..0xA7` | RAM_43 is 0..3; rotate-left produces 0,2,4,6 added to base 0xA0; second store uses +1; source-derived |
| `j7es.asm:1906` | `mov @R0,RAM_B` / `R0` | `write` | `IDATA` | `0xA0..0xA7` | RAM_43 is 0..3; rotate-left produces 0,2,4,6 added to base 0xA0; second store uses +1; source-derived |
| `j7es.asm:4614` | `mov A,@R0` / `R0` | `read` | `IDATA` | `0xAB` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es.asm:4630` | `mov @R0,A` / `R0` | `write` | `IDATA` | `0xAB` | reset path preserves R0=0xAB from the preceding sentinel read; source-derived |
| `j7es.asm:4658` | `mov @R0,#0` / `R0` | `write` | `IDATA` | `0x01..0x2C` | startup clear loop range; source-derived |
| `j7es.asm:4665` | `mov @R0,#0` / `R0` | `write` | `IDATA` | `0x2E..0xFF` | startup clear loop range; direct source trace shows no call or push in the loop; EAL is cleared before and throughout this clear loop; source-derived; intersects stack addresses only before runtime stack use |
| `j7es.asm:5900` | `mov A,@R0` / `R0` | `read` | `IDATA` | `0x93` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es.asm:8152` | `mov @R0,#0A5h` / `R0` | `write` | `IDATA` | `0xAB` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es.asm:8369` | `mov RAM_14,@R0` / `R0` | `read` | `IDATA` | `0x80` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es.asm:8371` | `mov RAM_15,@R0` / `R0` | `read` | `IDATA` | `0x81` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es.asm:8373` | `mov RAM_16,@R0` / `R0` | `read` | `IDATA` | `0x82` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es.asm:8375` | `mov RAM_17,@R0` / `R0` | `read` | `IDATA` | `0x83` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es.asm:8377` | `mov RAM_10,@R0` / `R0` | `read` | `IDATA` | `0x84` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es.asm:8379` | `mov RAM_11,@R0` / `R0` | `read` | `IDATA` | `0x85` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es.asm:8381` | `mov RAM_12,@R0` / `R0` | `read` | `IDATA` | `0x86` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es.asm:8383` | `mov RAM_13,@R0` / `R0` | `read` | `IDATA` | `0x87` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es.asm:10060` | `mov A,@R0` / `R0` | `read` | `IDATA` | `0xAC` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es.asm:10063` | `mov A,@R0` / `R0` | `read` | `IDATA` | `0xAD` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es.asm:10072` | `mov A,@R0` / `R0` | `read` | `IDATA` | `0xAC..0xAF` | four-element RAM arrays; literal bounds or R1=0..3; one lookup derives the group from the 0x80/0x84/0x88/0x8C loop; source-derived |
| `j7es.asm:10081` | `mov A,@R0` / `R0` | `read` | `IDATA` | `0xAC..0xAF` | four-element RAM arrays; literal bounds or R1=0..3; one lookup derives the group from the 0x80/0x84/0x88/0x8C loop; source-derived |
| `j7es.asm:10866` | `mov A,@R1` / `R1` | `read` | `IDATA` | `0xAC..0xAF` | four-element RAM arrays; literal bounds or R1=0..3; one lookup derives the group from the 0x80/0x84/0x88/0x8C loop; source-derived |
| `j7es.asm:10955` | `mov @R0,A` / `R0` | `write` | `IDATA` | `0x80..0x8F` | R0 begins at 0x80, writes four bytes per pass, and exits at 0x90; source-derived |
| `j7es.asm:10957` | `mov @R0,B` / `R0` | `write` | `IDATA` | `0x80..0x8F` | R0 begins at 0x80, writes four bytes per pass, and exits at 0x90; source-derived |
| `j7es.asm:10959` | `mov @R0,RAM_3` / `R0` | `write` | `IDATA` | `0x80..0x8F` | R0 begins at 0x80, writes four bytes per pass, and exits at 0x90; source-derived |
| `j7es.asm:10961` | `mov @R0,RAM_1` / `R0` | `write` | `IDATA` | `0x80..0x8F` | R0 begins at 0x80, writes four bytes per pass, and exits at 0x90; source-derived |
| `j7es.asm:11615` | `xch A,@R0` / `R0` | `read` | `IDATA` | `0xC0` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es.asm:11623` | `xch A,@R0` / `R0` | `read` | `IDATA` | `0xC1` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es.asm:11634` | `xch A,@R0` / `R0` | `read` | `IDATA` | `0xC2` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es.asm:12205` | `mov ACC,@R0` / `R0` | `read` | `IDATA` | `0x91` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es.asm:12214` | `mov @R0,A` / `R0` | `write` | `IDATA` | `0x91` | R0=0x91 is set immediately before the read/conditional update; source-derived |
| `j7es.asm:13983` | `mov @R0,#0` / `R0` | `write` | `IDATA` | `0xAC..0xAF` | four-element RAM arrays; literal bounds or R1=0..3; one lookup derives the group from the 0x80/0x84/0x88/0x8C loop; source-derived |
| `j7es.asm:14012` | `mov @R0,A` / `R0` | `write` | `IDATA` | `0xAC..0xAF` | four-element RAM arrays; literal bounds or R1=0..3; one lookup derives the group from the 0x80/0x84/0x88/0x8C loop; source-derived |
| `j7es.asm:14039` | `mov A,@R0` / `R0` | `read` | `IDATA` | `0xAC..0xAF` | four-element RAM arrays; literal bounds or R1=0..3; one lookup derives the group from the 0x80/0x84/0x88/0x8C loop; source-derived |
| `j7es.asm:14189` | `mov @R0,A` / `R0` | `write` | `IDATA` | `0xAC..0xAF` | four-element RAM arrays; literal bounds or R1=0..3; one lookup derives the group from the 0x80/0x84/0x88/0x8C loop; source-derived |
| `j7es.asm:14220` | `mov @R0,#0` / `R0` | `write` | `IDATA` | `0xAC..0xAF` | four-element RAM arrays; literal bounds or R1=0..3; one lookup derives the group from the 0x80/0x84/0x88/0x8C loop; source-derived |
| `j7es.asm:14240` | `mov A,@R0` / `R0` | `read` | `IDATA` | `0xAC..0xAF` | four-element RAM arrays; literal bounds or R1=0..3; one lookup derives the group from the 0x80/0x84/0x88/0x8C loop; source-derived |
| `j7es.asm:14342` | `mov @R0,A` / `R0` | `write` | `IDATA` | `0xAC..0xAF` | four-element RAM arrays; literal bounds or R1=0..3; one lookup derives the group from the 0x80/0x84/0x88/0x8C loop; source-derived |
| `j7es.asm:15145` | `mov @R0,#0D0h` / `R0` | `write` | `IDATA` | `0xA8` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es.asm:15152` | `mov @R0,#0` / `R0` | `write` | `IDATA` | `0x93` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es.asm:15185` | `mov @R0,A` / `R0` | `write` | `IDATA` | `0x92` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es.asm:15338` | `mov A,@R0` / `R0` | `read` | `IDATA` | `0x20..0xAF` | six caller-supplied CODE lookup lists terminate with zero; observed nonzero entries in the pinned BIN are below 0xC3; reference-BIN profile only; not a source-wide table guarantee |
| `j7es.asm:15488` | `mov @R0,A` / `R0` | `write` | `IDATA` | `0x93` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es.asm:15534` | `inc @R0` / `R0` | `read-write` | `IDATA` | `0x93` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es.asm:15963` | `subb A,@R0` / `R0` | `read` | `IDATA` | `0x73` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es.asm:15972` | `mov A,@R0` / `R0` | `read` | `IDATA` | `0x73` | the R0=0x73 pointer is preserved along the JC path to the read; source-derived |
| `j7es.asm:15992` | `mov @R0,A` / `R0` | `write` | `IDATA` | `0x91` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es.asm:16004` | `mov @R0,A` / `R0` | `write` | `IDATA` | `0xA9` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es.asm:16009` | `mov @R0,A` / `R0` | `write` | `IDATA` | `0xAA` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es.asm:16017` | `mov @R0,A` / `R0` | `write` | `IDATA` | `0xAA` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es.asm:16021` | `mov A,@R0` / `R0` | `read` | `IDATA` | `0x91` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es.asm:16040` | `mov ACC,@R0` / `R0` | `read` | `IDATA` | `0x91` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es.asm:16067` | `mov A,@R0` / `R0` | `read` | `IDATA` | `0xA9` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es.asm:16083` | `mov A,@R0` / `R0` | `read` | `IDATA` | `0xAA` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es.asm:16117` | `mov @R0,#0` / `R0` | `write` | `IDATA` | `0x91` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es.asm:16131` | `mov A,@R0` / `R0` | `read` | `IDATA` | `0xAA` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es.asm:16330` | `mov @R0,#0F3h` / `R0` | `write` | `IDATA` | `0xA8` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es.asm:16339` | `mov @R0,#0F7h` / `R0` | `write` | `IDATA` | `0xA8` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es.asm:16378` | `mov @R0,#0D0h` / `R0` | `write` | `IDATA` | `0xA8` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es.asm:16403` | `mov A,@R0` / `R0` | `read` | `IDATA` | `0x91` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es.asm:16405` | `mov @R0,A` / `R0` | `write` | `IDATA` | `0x91` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es.asm:16893` | `mov A,@R0` / `R0` | `read` | `IDATA` | `0xA9` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es.asm:16909` | `mov A,@R0` / `R0` | `read` | `IDATA` | `0xAA` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es.asm:16935` | `mov @R0,A` / `R0` | `write` | `IDATA` | `0x93` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es.asm:17241` | `mov A,@R0` / `R0` | `read` | `IDATA` | `0x93` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es.asm:17253` | `mov A,@R0` / `R0` | `read` | `IDATA` | `0xA9` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es.asm:17294` | `mov A,@R0` / `R0` | `read` | `IDATA` | `0xA9` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es.asm:17310` | `mov A,@R0` / `R0` | `read` | `IDATA` | `0xAA` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es.asm:17342` | `mov A,@R0` / `R0` | `read` | `IDATA` | `0xA9` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es.asm:17390` | `mov A,@R0` / `R0` | `read` | `IDATA` | `0xA9` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es.asm:17438` | `mov A,@R0` / `R0` | `read` | `IDATA` | `0xA9` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es.asm:17483` | `mov A,@R0` / `R0` | `read` | `IDATA` | `0xA9` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es.asm:17524` | `mov A,@R0` / `R0` | `read` | `IDATA` | `0xA9` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es.asm:17556` | `mov A,@R0` / `R0` | `read` | `IDATA` | `0xA9` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es.asm:17588` | `mov A,@R0` / `R0` | `read` | `IDATA` | `0xA9` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es.asm:17620` | `mov A,@R0` / `R0` | `read` | `IDATA` | `0xA9` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es.asm:17652` | `mov A,@R0` / `R0` | `read` | `IDATA` | `0xA9` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es.asm:17685` | `mov A,@R0` / `R0` | `read` | `IDATA` | `0xA9` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es.asm:18381` | `mov A,@R0` / `R0` | `read` | `IDATA` | `0xA9` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es.asm:18532` | `mov A,@R0` / `R0` | `read` | `IDATA` | `0xA9` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es.asm:18647` | `mov @R0,#0D0h` / `R0` | `write` | `IDATA` | `0xA8` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es.asm:18648` | `mov S0RELL,@R0` / `R0` | `read` | `IDATA` | `0xA8` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es.asm:18709` | `mov A,@R0` / `R0` | `read` | `IDATA` | `0xA9` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es.asm:18834` | `mov A,@R0` / `R0` | `read` | `IDATA` | `0xA9` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es.asm:18932` | `mov A,@R0` / `R0` | `read` | `IDATA` | `0xA9` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es.asm:19493` | `mov A,@R0` / `R0` | `read` | `IDATA` | `0xA9` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es_funcs.asm:55` | `mov @R0,A` / `R0` | `write` | `IDATA` | `0xB5` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es_hsp_f.asm:10` | `mov A,@R0` / `R0` | `read` | `IDATA` | `0x91` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es_hsp_f.asm:12` | `mov @R0,A` / `R0` | `write` | `IDATA` | `0x91` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es_hsp_m.asm:12` | `subb A,@R0` / `R0` | `read` | `IDATA` | `0xB0` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es_hsp_m.asm:16` | `mov @R0,A` / `R0` | `write` | `IDATA` | `0xB0` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es_hsp_m.asm:20` | `subb A,@R0` / `R0` | `read` | `IDATA` | `0xB1` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es_hsp_m.asm:24` | `mov @R0,A` / `R0` | `write` | `IDATA` | `0xB1` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es_hsp_m.asm:27` | `inc @R0` / `R0` | `read-write` | `IDATA` | `0xB2` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es_hsp_m.asm:31` | `add A,@R0` / `R0` | `read` | `IDATA` | `0xB3` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es_hsp_m.asm:32` | `mov @R0,A` / `R0` | `write` | `IDATA` | `0xB3` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es_hsp_m.asm:36` | `addc A,@R0` / `R0` | `read` | `IDATA` | `0xB4` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es_hsp_m.asm:37` | `mov @R0,A` / `R0` | `write` | `IDATA` | `0xB4` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |
| `j7es_hsp_m.asm:42` | `mov B,@R0` / `R0` | `read` | `IDATA` | `0xB0..0xB5` | macro initializes R0=0xB0 and increments through the first span; macro template; call expansion and path reachability not implied |
| `j7es_hsp_m.asm:54` | `xch A,@R0` / `R0` | `read` | `IDATA` | `0xB2..0xB4` | macro resets R0=0xB2 for a three-iteration loop; macro template; call expansion and path reachability not implied |
| `j7es_hsp_m.asm:86` | `mov @R0,#2` / `R0` | `write` | `IDATA` | `0x92` | same-source-block literal MOV plus INC/DEC; source-local; not a reachability proof |

## Ограничения

- The lexical pass tracks only a literal register load and same-block INC/DEC; manual ranges encode separately reviewed branch, loop, or caller profiles.
- Source sites are not expanded into executed instructions and do not prove call reachability, conditional selection, execution count, cross-context lifetime, or reference-BIN source identity.
- MOVX @R0/@R1 is classified as XDATA and must not be merged with indirect IDATA even where the numeric address is equal.
- An IDATA address at or above 0x80 is upper internal RAM for indirect access; a direct access at the same byte address may denote an SFR and is a separate namespace.
- The reference-BIN lookup profile and startup clear's EAL-masked stack traversal are preserved as explicit qualifications, not generalized to other images or board profiles.
