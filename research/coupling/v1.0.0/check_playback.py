"""Optional integration test with ParaView's pvpython, against the distributed zip."""

from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from paraview.simple import PVDReader, GetParaViewVersion

with TemporaryDirectory() as tmp:
    with ZipFile(Path(__file__).resolve().parent / "results/Task7-ParaView.zip") as archive:
        archive.extractall(tmp)
    source = PVDReader(FileName=str(Path(tmp) / "ligament.pvd"))
    times = list(source.TimestepValues)
    assert times == [0.0, 1.0, 2.0, 5.0, 10.0]
    last = -1.0
    for time in times:
        source.UpdatePipeline(time=time)
        assert source.GetDataInformation().GetNumberOfCells() == 46152
        lo, hi = source.CellData["cleaved_percent"].GetRange()
        assert lo >= 0 and last < hi <= 1
        assert source.CellData["ruptured"].GetRange()[1] == 0
        last = hi
        print(time, lo, hi)
    assert abs(last - 0.99501662508319) < 1e-8
    print("PASS ParaView", GetParaViewVersion(), "five snapshots")
