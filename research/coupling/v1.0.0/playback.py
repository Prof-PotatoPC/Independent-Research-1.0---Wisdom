"""Create a portable ParaView collection from the five stored FE snapshots."""

from pathlib import Path
from tempfile import TemporaryDirectory
import sys
import xml.etree.ElementTree as ET
from zipfile import ZipFile, ZIP_DEFLATED
import meshio
import numpy as np
from kinetics import OUT

GUIDE = """Task 7   /   FDI 31   /   Conditional protection scenario
Extract this entire folder. Open ligament.pvd in ParaView, click Apply,
select cleaved_percent under Coloring and set the color range to 0 through 1.
Use Play or step through 0, 1, 2, 5 and 10 seconds of exposure.
The snapshots are unevenly spaced. Read the time display for elapsed seconds.
For fiber_strain_percent set a range of -11 to 11. Positive means stretched.
third uses 1 cervical, 2 middle, 3 apical. fiber_scale is a fraction.
ruptured is zero throughout because mechanical failure was disabled.
Use Slice at the origin with X Normal to see a longitudinal section.

Only the ligament is shown. Coordinates are reference mm. The root was
displaced 0.024 mm in the 6 seconds before frame 0, then held in place.
Colors show modeled fields. There is no validated human cleavage rate.
A change in local access can reproduce the same pattern. See regional.csv
for other scenarios. Strain and cleavage in that CSV are fractions.

Geometry adapted by remeshing, isolating the ligament and adding simulated fields.
Cristian Díaz, Carlos Andres Ferro Sanchez and Oscar Campo (2024), Data of 3D
models of human jaw with teeth, ligaments, and bone structures, Mendeley Data v1.
https://doi.org/10.17632/97c3pf8h2h.1
CC BY 4.0 https://creativecommons.org/licenses/by/4.0/
"""


def export(target):
    mesh = meshio.read(OUT / "protect.vtu")
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        root = ET.Element("VTKFile", type="Collection", version="0.1", byte_order="LittleEndian")
        group = ET.SubElement(root, "Collection")
        for t in (0, 1, 2, 5, 10):
            name = f"ligament_{t:02d}.vtu"

            def field(key):
                return mesh.cell_data[f"{key}_{t}s"][0]

            data = dict(
                third=mesh.cell_data["third"],
                cleaved_percent=[100 * field("cleaved")],
                fiber_strain_percent=[100 * field("strain")],
                fiber_scale=[field("fiber_scale")],
                ruptured=[field("ruptured")],
            )
            meshio.write_points_cells(folder / name, mesh.points, mesh.cells, cell_data=data)
            reread = meshio.read(folder / name)
            for key, val in data.items():
                np.testing.assert_array_equal(reread.cell_data[key][0], val[0])
            ET.SubElement(group, "DataSet", timestep=str(t), group="", part="0", file=name)
        ET.ElementTree(root).write(folder / "ligament.pvd", encoding="utf-8", xml_declaration=True)
        (folder / "Open first.txt").write_text(GUIDE, encoding="utf-8")
        with ZipFile(target, "w", compression=ZIP_DEFLATED) as z:
            for path in sorted(folder.iterdir()) + [OUT / "regional.csv"]:
                z.write(path, path.name)
        with ZipFile(target) as z:
            assert z.testzip() is None
            entries = ET.fromstring(z.read("ligament.pvd")).findall("Collection/DataSet")
            assert [int(e.get("timestep")) for e in entries] == [0, 1, 2, 5, 10]
            assert all(e.get("file") in z.namelist() for e in entries)


if __name__ == "__main__":
    export(Path(sys.argv[1]))
