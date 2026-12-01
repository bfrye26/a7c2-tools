# Open Gate persistence research — Sony A7C II 2.01

**Status:** offline research only. An offline firmware candidate has been built
and cryptographically verified; it has **not** been installed, flashed or run on
a camera.

**Target:** 3840×2560 (4K open gate) at 24p/25p, and optionally 5760×3840
(5.7K), persisting after a battery pull.

**Source kit:** [ArcaneLantern/a7cii-open-gate-test](https://github.com/ArcaneLantern/a7cii-open-gate-test)
(kit 1.0, 2026-12-01), **GPL-3.0**. This fork is PolyForm Noncommercial 1.0.0;
the licenses are incompatible for combined code, so any work derived from the
kit must stay in a separate GPL-3.0 tool and cannot be merged into the desktop
installer.

## What the kit does

- The ordinary apply sends pinned libraries over USB, they write runtime memory,
  and are removed. A cold boot (battery out ~10 s) returns the camera to stock.
- The apply does write a temporary `libJit.so` to the service partition
  (`nflasha6`, flash) and deletes it. An interrupted run can leave a library
  file; the runner has explicit cleanup and `--remove-library` handling.
- It is a field test, not a permanent installer:
  - 4K and 5.7K have recorded on a contributor’s A7C II.
  - The De-Squeeze menu reportedly works (kit 0.8).
  - 6.9K, beyond-5.7K, S-I and HEVC modes are emulated but not run on an A7C II.
- Open issues that matter for a permanent build:
  - **#12:** hot/dead pixels in open-gate recordings; sensor pixel correction is
    not applied to the open-gate path.
  - **#9:** a card swap produced a 16:9 image inside a 3:2 frame.

## Preliminary patch mapping

From the kit’s generated headers and code comments, the 4K path is not one
uniform kind of patch:

| Kit step | What changes | Likely storage | Static firmware candidate? |
| --- | --- | --- | --- |
| 1. DMM raw buffer (`dmmwb4688`) | DMM unit size/records | `DmmCfg.bin` plus runtime DMM records | Partial; allocation-dependent |
| 2. Sensor record (`ogsq`) | 13 sites + a 0x170-byte stored record | `cpapp-b.bin` for the sites; record is runtime | Sites yes; record needs confirmation |
| 3. Output size (`outsz2560`) | Coprocessor scaler/output words | CP RAM; **not in the file** | **No** — needs a code patch or loader |
| 4. Encoder (`ogfile2560_hs_s`) | `av-cam.bin` file offsets plus `libmpr.so`/`appFw.so` code/data | Firmware files | Strong |
| 5. Rear screen 3:2 (`lcdfill`) | Display tables/records | CP/appFw data | Partial |
| DsQ menu (`dsqmenu`) | Menu tables and preview code | `appFw.so` | Strong, if enabled |

### Offline verification (2026-12-01)

The official 2.01 images were extracted locally from the user-supplied
`BODYDATA.DAT` (not committed). The stock bytes at every tested site match:

- `cpapp-b.bin`: 13/13 sensor sites match.
- `av-cam.bin`: 132/132 encoder entries match.
- `libmpr.so`: 9/9 entries match.
- `appFw.so`: 101/101 C2/De-Squeeze entries match.
- `appFw.so` SHA-256 prefix `2ea02f7ecbc5bb91…`, as named by the kit header.

The 0x170-byte stored sensor record could not be found in
`cpapp-b.bin`, `av-cam.bin`, `libmpr.so`, `appFw.so` or `DmmCfg.bin` by
matching its changed bytes. It appears to be built at runtime, not copied from
one of those files. The drive-parameter records that the kit patches at
`0xd57c18`/`0xd587d0` are in `cpapp-b.bin`, so the record may be derived from
them at boot; this still needs confirmation.

The decisive blocker is the **output size**. The kit’s own design file says:

> `cpapp-b.bin, RAM only: these bytes are not in the file`

The 3840×2560 entry at `0x1a531c8` is outside the `cpapp-b.bin` file mapping and
is filled by the coprocessor’s setup code. File patches can cover the DMM,
sensor sites, encoder and rear-screen tables, but they cannot set that one
output-size word by data alone.

**Offline code patch tested (2026-12-01):** the size-table setup function is at
`0x4b7354` (Thumb, 922 bytes). The 4K entry is written at `0x4b741a`:

```
strh.w r3, [r4, #0x98]   ; width 3840
strh.w r2, [r4, #0x9a]   ; height 2160
str.w  r1, [r4, #0x9c]   ; memory id 0x2d9
```

`r2` is shared by several height stores, so changing it globally would alter
other size classes. An offline test used a branch to a small code cave at
`0xd2f3e0` (inside the trailing zero padding) that stores width 3840, height
2560 and id 0x2d9, then returns. The kit’s own `emu_size_table.py` run against
the patched `cpapp-b.bin` produced:

- class 4 entry 1 (`0x1a531c8`): **3840 × 2560**, id 0x2d9;
- class 3 and every other class: unchanged;
- 105 stores, same as stock.

This proves a **single code patch can replace the runtime output-size write**.
It does not prove the real camera executes the cave, that the patched table is
accepted by the scaler, or that the stored record is correct.

The rear-screen words at `0x1f8f4c` and `0xec435*` are in `cpapp-b.bin` at
`address - 0x108000` and match the file byte for byte, so those are static
candidates. DMM has explicit `file_offset_of_the_same_field` values in
`DmmCfg.bin` (`0x7fa0`, `0x7fb4`, `0x7ee8`, `0x7efc`), so it is also a static
candidate.

Preliminary site counts from the kit’s generated headers (verified stock bytes
where noted above):

| Group | Count |
| --- | ---: |
| DMM sites / records / parents | 4 / 4 / 4 |
| Sensor sites + stored record | 13 sites, 31 record bytes |
| Output-size CP words + guards | 1 + 2 |
| Encoder `av-cam.bin` writes + `libmpr.so` writes | 101 + 4 |
| Rear-screen CP words + guards | 7 + 11 |
| C2/De-Squeeze `appFw.so` code writes | about 94 |

The encoder group is the strongest static-file candidate. The CP/DMM/record
groups are the ones that may need a boot-time apply.

The kit itself says the libraries write “camera memory”, and its AGENTS.md
distinguishes the ordinary RAM-only kit from a **start-up loader**. The
`expected_mp_*` headers explicitly label `av-cam.bin` entries as file offsets;
the 5/6 sensor sites are checked against `cpapp-b.bin` at
`address - 0x108000`. That is enough to justify a file-patch experiment for
those sites, but not enough to claim the whole state can live in firmware.

## Two architectures

### A. Static firmware patch

Patch the official 2.01 files so the camera initializes the open-gate state at
boot:

- `cpapp-b.bin` sensor sites and, if the record is file-backed, its record.
- `av-cam.bin`, `libmpr.so`, `appFw.so` encoder/menu sites.
- `DmmCfg.bin` and CP tables if they initialize the buffer/scaler at boot.

Then sign and build a `BODYDATA.DAT` with the existing desktop firmware builder
and install via card update.

**Advantages:** no boot hook, no permanent code execution, no loader counting.
**Open question:** whether every runtime field is copied from a file at boot. If
not, the camera may boot but open gate will be incomplete or unstable.
**Risk:** a bad firmware can boot-loop before USB; recovery depends on the card
updater still running.

### B. Boot-time loader

A preload hook applies the pinned libraries after boot, every power-on.

**Advantages:** covers runtime-only fields and can reuse the kit’s exact steps.
**Disadvantages:** the highest-risk class. The kit’s own history records a
loader fault that put a camera into a restart loop and made USB recovery
impossible. Its AGENTS.md requires:

- full emulation of the exact loader before install;
- one helper per boot, with a claim only one process can win;
- self-removal after two cold boots without a card or two crash loops;
- no raw block writes, no boot-config writes, no settings backup writes;
- RAM-only rehearsal on a real camera before any flash install;
- the owner’s explicit go-ahead for the install.

A loader also has to reach multiple processors (AP, CP, and the av-cam/DSP
path); a single AP preload hook may not cover the CP/DSP initialization order.

### C. Hybrid (most likely to work)

Static-patch the file-backed encoder/sensor/menu defaults, then use a minimal
loader only for the runtime fields that remain. This has the best chance of a
complete state, but combines both risk sets. Do not start with this.

## Licensing and distribution

- The kit is GPL-3.0. A tool that copies or derives its patch tables must be
  GPL-3.0 and distributed with source. It cannot be merged into this
  PolyForm-noncommercial app or its installer.
- A patched firmware image also contains Sony firmware. Do not redistribute
  complete images or original vendor files; keep them local and user-supplied.
- Get the kit author’s position before publishing a patch pack or loader. A
  clean-room reimplementation would require independent evidence, not copied
  tables.

## Phased plan

### Phase 0 — offline mapping (no camera)

1. Extract official ILCE-7CM2 2.01 files from the user-supplied `BODYDATA.DAT`:
   `appFw.so`, `cpapp-b.bin`, `av-cam.bin`, `libmpr.so`, `DmmCfg.bin`,
   `vcd_firmware_imola2.bin`, `DeviceInfo.xml`.
2. Parse every kit site from the generated `expected_*` headers and classify:
   file offset, runtime address, copied record, allocation.
3. Confirm every “old” byte against the official files; record SHA-256 of each
   source and every window.
4. Produce a manifest with only static candidates. No image is built yet.

### Phase 1 — emulator

1. Use the A7C II QEMU/Unicorn research (`chocotan/a7c2-qemu`, the kit’s
   emulator) to test the static manifest and boot initialization.
2. Verify the record/DMM/CP fields are initialized from the patched files.
3. Stop if the emulator cannot model the path.

### Phase 2 — RAM-only loader rehearsal

Only if Phase 1 shows runtime fields are missing:

1. Build a loader that runs from the RAM disk, started over USB, not installed
   on flash.
2. Reuse the kit’s pinned libraries or a single combined library; preserve every
   old-value guard and SHA pin.
3. Test on a **sacrificial** A7C II with a known recovery path (service tooling,
   serial/Fastboot where applicable, official card update, trust backup).
4. Cold boot, record, power-cycle and recovery tests.

### Phase 3 — static firmware candidate

1. Build a signed candidate from official 2.01 plus the static manifest.
2. Verify file windows, signatures and trust before any card update.
3. Test on the sacrificial body only. Confirm cold boot, 4K/5.7K recording,
   rear screen, menus, playback, stills, USB and recovery.
4. Keep 5.7K, De-Squeeze and the newer modes out of the first candidate.

### Phase 4 — loader install (only if required)

Do not begin without all of:

- a sacrificial body and a tested recovery path;
- full emulation and storm/broken-claim tests;
- self-removal proven without a computer;
- explicit owner approval for this install;
- an acceptance that the camera may be lost.

## Prerequisites and unknowns

- **Sacrificial camera:** required before Phase 2. Do not use a primary body.
- **Recovery:** official 2.01 card update, same-body trust backup, service or
  serial access. A boot-looping app may not expose USB Mass Storage.
- **Hot pixels:** issue #12 is unresolved. A permanent build would bake it in.
- **Card swap:** issue #9 is unresolved; test card removal/reinsertion.
- **Trust:** this fork uses its own firmware signing identity; install First
  Trust from this build before a candidate firmware.
- **Record source:** whether the 0x170-byte stored record is copied from
  `cpapp-b.bin`, generated from sensor calibration, or built at runtime.
- **DMM allocation:** whether patching `DmmCfg.bin` is enough or the runtime
  allocator must be changed.
- **CP/DSP reachability:** a loader on AP may not reach CP/av-cam before they
  initialize; a hybrid file/loader design may be unavoidable.

## Current recommendation

Phase 0 now has a viable shape:

1. **DMM:** patch the four `DmmCfg.bin` fields at `0x7fa0`, `0x7fb4`, `0x7ee8`
   and `0x7efc` (the kit gives the file offsets of the same fields).
2. **Sensor:** patch the 13 `cpapp-b.bin` sites; the 0x170 record is believed to
   be derived from the two 3000-byte drive-parameter records at boot, but that
   is unproven.
3. **Output size:** patch `cpapp-b.bin` with the tested code cave above.
4. **Encoder:** patch the 101 `av-cam.bin` and 4 `libmpr.so` file sites.
5. **Rear screen:** patch the seven `cpapp-b.bin` words at
   `address - 0x108000`; they match the file.
6. **Record:** still unverified; if it is not derived from the patched sensor
   records, a small init/code patch is needed.

This would make the open-gate state part of the firmware image, with no startup
loader and no flash hook. It is now a **build-and-test problem**, not a
missing-mechanism problem.

### Offline candidate built (2026-12-01)

A candidate was assembled locally with:

- `cpapp-b.bin`: 13 sensor sites, 7 rear-screen words, and the tested 4K
  output-size code cave;
- `DmmCfg.bin`: four file fields;
- `av-cam.bin`: 101 encoder writes;
- `libmpr.so`: 4 encoder writes;
- unchanged `appFw.so` (the base 4K path does not need the C2/De-Squeeze code).

The partition images were rebuilt with the same member lengths, the TAR was
overlaid, and the candidate was signed with this fork’s identity. Verification
reported:

- model **ILCE-7CM2**, version **2.01**;
- outer CRC valid;
- RSA signature valid;
- every native encrypted block checksum valid;
- `plaintext_byte_readback` true;
- all three replaced partition members read back byte-identical.

This is cryptographic and offline validation only. It is **not** evidence that
the camera boots, that the code cave is executable on the real coprocessor, that
the scaler accepts 2560, or that the stored 0x170 record is correct.

The offline candidate is built, but **do not install it on a primary camera**.
The first boot could fail before USB Mass Storage, so the card-update recovery
path may not be reachable. The next meaningful step is a sacrificial body with
a tested recovery path; before that, the candidate should be treated as an
analysis artifact, not a release.
If Phase 0 shows the record/DMM/scaler fields are runtime-only, the project
should either stop at a reapply-on-connect companion or proceed to a loader
under the kit’s AGENTS.md rules — not a quick firmware patch.
