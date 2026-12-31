"""Check the installable ZIP and execute its Lua specialization for all four trailers."""
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / 'build' / 'FS25_R3DAnhaengerPack.zip'
TRAILERS = {
    'r3dTK15': (2, (15000, 20000), 24500),
    'r3dDK15': (2, (15000, 20000), 26900),
    'r3dDK20': (3, (20000, 26500), 34900),
    'r3dTK20': (3, (20000, 26500), 32900),
}
BRANDS = ['CONTINENTAL', 'MICHELIN', 'BKT', 'ALLIANCE']


def run():
    with ZipFile(PACKAGE) as archive, TemporaryDirectory() as work:
        names = {path.name for path in (ROOT / 'mod').iterdir() if not path.name.startswith('.')}
        assert archive.testzip() is None and len(archive.namelist()) == len(names)
        assert set(archive.namelist()) == names
        for name in names:
            data = archive.read(name)
            assert data == (ROOT / 'mod' / name).read_bytes(), name
            if name.endswith('.dds'):
                assert data.startswith(b'DDS '), name

        desc = ET.fromstring(archive.read('modDesc.xml'))
        assert desc.findtext('author') == 'R3D42'
        assert desc.findtext('version') == '1.1.0.0'
        assert desc.find('multiplayer').get('supported') == 'false'
        assert desc.find('dependencies') is None
        assert desc.findtext('iconFilename') in names
        assert [node.get('xmlFilename') for node in desc.findall('storeItems/storeItem')] == [
            model + '.xml' for model in TRAILERS]
        assert [node.get('name') for node in desc.findall('vehicleTypes/type')] == list(TRAILERS)
        specialization, = desc.findall('specializations/specialization')
        script = Path(work) / 'R3DSideHold.lua'
        assert specialization.get('filename') == script.name
        script.write_bytes(archive.read(script.name))
        probe = Path(work) / 'R3DStandProbe.lua'
        assert [node.get('filename') for node in desc.findall('extraSourceFiles/sourceFile')] == [probe.name]
        probe.write_bytes(archive.read(probe.name))
        subprocess.run(['lua', ROOT/'tests/check_stand_probe.lua', probe], check=True)

        for model, (axles, capacity, price) in TRAILERS.items():
            vehicle = ET.fromstring(archive.read(model + '.xml'))
            assert vehicle.get('type') == model
            assert vehicle.findtext('storeData/category') == 'trailers'
            assert int(vehicle.findtext('storeData/price')) == price
            assert vehicle.findtext('storeData/image') in names
            assert vehicle.find('attacherJoints/attacherJoint').get('jointType') == 'trailer'
            loads = vehicle.findall('fillUnit/fillUnitConfigurations/fillUnitConfiguration/fillUnits/fillUnit')
            assert tuple(int(load.get('capacity')) for load in loads if 'capacity' in load.attrib) == capacity
            assert [tip.find('animation').get('name') for tip in vehicle.findall('.//tipSide')] == [
                'tipAnimationRear', 'tipAnimationLeft', 'tipAnimationRight']
            wheels = vehicle.findall('wheels/wheelConfigurations/wheelConfiguration')
            assert [wheel.get('brand') for wheel in wheels] == BRANDS
            nodes = [f'wheel{axle}{side}' for axle in range(1, axles+1) for side in ('Left', 'Right')]
            for wheel in wheels:
                assert [physics.get('repr') for physics in wheel.findall('wheels/wheel/physics')] == nodes

            scene = ET.fromstring(archive.read(vehicle.findtext('base/filename')))
            assert scene.find('Shapes').get('externalShapesFile') in names
            for entry in scene.findall('Files/File'):
                filename = entry.get('filename')
                assert filename.startswith(('$data/', '$dataS/')) or filename.replace('.png', '.dds') in names
            result = subprocess.check_output(['lua', ROOT/'tests/check_side_hold.lua', script, model[3:].lower()])
            assert json.loads(result)['simulated_runs'] == 12
    print('OK: four trailers, both capacities, four tire sets, three tip sides and 48 Lua simulations')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run tests with assertions enabled')
    run()
