import pathlib, unittest, xml.etree.ElementTree as ET
ROOT=pathlib.Path(__file__).resolve().parents[2]
MANIFESTS=(ROOT/"manifests/camellia-android16-pinned.xml",ROOT/"local_manifests/camellia.xml")
class SourceManifestTests(unittest.TestCase):
 def test_manifests_are_well_formed_and_have_unique_project_paths(self):
  for path in MANIFESTS:
   with self.subTest(manifest=path.name):
    root=ET.parse(path).getroot(); projects=root.findall("project")
    self.assertTrue(projects)
    paths=[p.get("path") for p in projects]
    self.assertTrue(all(paths))
    self.assertEqual(len(paths),len(set(paths)),"duplicate checkout path")
 def test_every_project_revision_is_explicit(self):
  for path in MANIFESTS:
   with self.subTest(manifest=path.name):
    root=ET.parse(path).getroot()
    for project in root.findall("project"):
     self.assertTrue(project.get("revision"),f"unpinned project: {project.get('name')}")
if __name__=="__main__": unittest.main()
