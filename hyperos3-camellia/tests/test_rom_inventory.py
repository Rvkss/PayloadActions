import importlib.util, pathlib, unittest
MODULE_PATH = pathlib.Path(__file__).parents[1] / 'tools' / 'rom_inventory.py'
SPEC = importlib.util.spec_from_file_location('rom_inventory', MODULE_PATH)
MODULE = importlib.util.module_from_spec(SPEC); SPEC.loader.exec_module(MODULE)
class ClassificationTests(unittest.TestCase):
    def test_privileged_apk(self): self.assertEqual(MODULE.classify(pathlib.PurePosixPath('system/priv-app/Settings/Settings.apk'), '.apk'), 'privileged_apk')
    def test_overlay_apk(self): self.assertEqual(MODULE.classify(pathlib.PurePosixPath('product/overlay/Theme.apk'), '.apk'), 'overlay_apk')
    def test_framework_jar(self): self.assertEqual(MODULE.classify(pathlib.PurePosixPath('system/framework/services.jar'), '.jar'), 'framework_jar')
    def test_permission_xml(self): self.assertEqual(MODULE.classify(pathlib.PurePosixPath('product/etc/permissions/privapp-permissions.xml'), '.xml'), 'permissions_or_sysconfig_xml')
if __name__ == '__main__': unittest.main()