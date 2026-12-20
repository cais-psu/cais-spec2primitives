# References

Copies of the source documents and models for the Spec2Primitives conference and journal scopes. They were copied on 2026-10-23 from `cais-spade-llm` and are unchanged, except for the product name in the product order (see below). File names are kept exactly as in the source repository.

## Products

On 2026-12-06 `NIST_assembly_instructions.pdf` moved to `spec2primitives/specification/products/`, because the product agent reads it, and later that day on to `spec2primitives/products/nist_task_board_1/`. What stays in `references/` is never read by the code. The table keeps its record.

| File | Content | Copied from |
| --- | --- | --- |
| `NIST_assembly_instructions.pdf`, now in `spec2primitives/products/nist_task_board_1/` | NIST assembly manual, 6 pages. SHA-256 matches `approved_sources.json` on `icra-2027`. Its parts list (page 2) has part numbers and costs, but no dimensions. | `cais_spade_llm/spec2primitives/references/products/` on `icra-2027` (6555e61) |
| `products/assembly_board_specifications.pdf` (deleted 2026-12-06 by the author's decision) | A parts list titled "NIST Task Board #1 Parts List", 2 pages, with a "Dimensions" column (for example, Medium Gear: outer Ø 42 mm, thickness 10 mm, bore Ø 10 mm). It differed from the list in the NIST manual: no 4 mm rod or bar (`RGOCG4-50`, `KET4`), and rods and bars renamed as circular and rectangular pins. Who made it was not recorded. Part dimensions will come from the NIST CAD files instead. A copy remains in the git history of `cais-spade-llm` (commit d960aee). | `cais_spade_llm/specification/products/specifications/` on `main` (d960aee); deleted on `icra-2027` |
| `products/assembly_board-v1-recovery-framework.json` | Kept here as the reference result. Product order with the hand-written `processPlan` (`print_part`, `trim`, `assembly`). On 2026-11-25 `product` and `objective` were changed from `assembly_board-v1` to the official name, NIST Task Board #1. `product_jid` and the file name still use `assembly_board-v1`. | `cais_spade_llm/specification/products/orders/` at c176f14 |

The NIST CAD files (`Gear_Medium.STL` and others) were copied on 2026-12-20 to `spec2primitives/products/nist_task_board_1/cad/`, from `ros2/cais_lab_robotics/cad_models/` of `cais-spade-llm`: 34 STL files, 33 MB, identical to those on `icra-2027`, where they are listed in `approved_sources.json`. They are not in git (see `.gitignore`), so a new copy of this repository has to take them from there again. Until 2026-12-20 they had not been copied.

## Resources

| File | Resource | Copied from |
| --- | --- | --- |
| `resources/robots/xArm-user-manual.pdf`, `resources/robots/xArm-gripper.pdf` | xArm 6 and its gripper | `cais_spade_llm/specification/resources/parameters/` |
| `resources/robots/ur5e-user-manual.pdf`, `resources/robots/ur5e-gripper.pdf` | UR5e and its gripper | same |
| `resources/printer/prusa-mk4_parameters.pdf`, `resources/printer/prusa_slicer_command_manual.pdf` | Prusa MK4 (`3D Printing Station`, Gazebo model `prusa_mk4_2`) | same |
| `resources/materials/PLA.pdf`, `PETG.pdf`, `ASA.pdf` | Printing material datasheets | `cais_spade_llm/specification/resources/materials/` |

These resources have no manual in the repository. They are described only by `plant_models/recovery_framework_gazebo.json`:

- `M1`, `M2`: `bantam_tools_desktop_cnc` (model reference https://bantamtools.com/products/bantam-tools-desktop-cnc-milling-machine)
- `KMR`: KUKA KMR iiwa, with an LBR iiwa 14 R820 arm and an OnRobot RG2 gripper
- `Conveyor`, `Buffer For Machined parts`, `Storage`, `Exit`

## Plant model and ontology

| File | Content | Copied from |
| --- | --- | --- |
| `plant_models/recovery_framework_gazebo.json` | Recovery-framework plant: resources, `process_capabilities`, `resource_programs` (functions and primitives per resource) | `cais_spade_llm/initialization/` at c176f14 |
| `ontology/spec2primitives_ppr_tbox.owl` | PPR TBox used by the ICRA 2027 implementation | `cais_spade_llm/spec2primitives/ontology/` on `icra-2027` |
| `ontology/spec2primitives_workcell_profile.json` | ICRA workcell: `xarm6` and `ur5e` `capableOf` `assembly` | `cais_spade_llm/spec2primitives/config/workcell_profile.json` on `icra-2027` |

## Naming differences to review

- The plant and the order use `KET4_Square_4mm` to `KET16_Square_16mm` and `RGOCG4-50_Round_4mm` to `RGOCG16-50_16mm`. The parts list in the NIST manual (page 2) has `RGOCG4-50` to `RGOCG16-50` and `KET4` to `KET16`, which match these names apart from the suffixes. Corrected on 2026-12-06: an earlier version of this note said there were no 4 mm items; that was true only of `assembly_board_specifications.pdf` (deleted 2026-12-06), which had rectangular pins of 8 mm × 7 mm × 300 mm, 12 mm × 8 mm × 300 mm and 16 mm × 10 mm × 300 mm and no 4 mm items.
- The parts list gives the gears as purchased parts (`GEABP1.0-20-10-B-10` and others). The order gives them `print_part`.
