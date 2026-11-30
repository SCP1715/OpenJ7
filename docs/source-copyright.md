# Copyright headers for OpenJ7 source files

Every original OpenJ7 source file must carry the appropriate project copyright
header. Apply the component-specific form to firmware, the editor, and each
generator (including the `.j7` and A2L generators). Keep third-party and
generated files under their own applicable notices; do not overwrite their
existing copyright or license headers.

## Firmware core

Use this header for the OpenJ7 firmware core:

```c
/*
 * OpenJ7 Firmware Core
 * Copyright (C) 2026 Constantin Veltmann
 *
 * Based on the j7esa project (originally licensed under LGPLv3).
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License.
 */
```

## Other components

For the editor and each independently maintained tool or generator, use the
same copyright and GPL-3.0 grant with its actual component name, for example:

```c
/*
 * OpenJ7 Calibration Editor
 * Copyright (C) 2026 Constantin Veltmann
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License.
 */
```

Use `OpenJ7 J7 Generator`, `OpenJ7 A2L Generator`, or the relevant tool name
instead of `OpenJ7 Calibration Editor`. Include the J7ESA attribution only in
components whose implementation is actually based on that project; do not
label clean-room editor or generator code as derived from J7ESA. Before the
repository is published, verify that each component's source provenance,
third-party notices, and repository license agree with its header.

The year and copyright holder above are the project's requested attribution;
future files should follow the repository's chosen year-update policy rather
than inventing a different holder.
