import xml.etree.ElementTree as ET
import zipfile

from bambu3mf import BambuProject
from bambu3mf.project import BAMBU_APPLICATION


class TestBambuApplicationDefault:
    def test_default_is_a_bambu_studio_version(self):
        assert BAMBU_APPLICATION == "BambuStudio-02.05.00.66"


class TestAppVersionConfigurable:
    def test_custom_app_version_in_metadata(self, tmp_path):
        out = tmp_path / "out.3mf"
        project = BambuProject(app_version="BambuStudio-99.00.00.01")
        project.save(str(out))
        with zipfile.ZipFile(out) as z:
            xml_bytes = z.read("3D/3dmodel.model")
        root = ET.fromstring(xml_bytes)
        ns = root.tag.split("}")[0] + "}" if "}" in root.tag else ""
        metadata = {
            m.get("name"): m.text for m in root.findall(f"{ns}metadata")
        }
        assert metadata["Application"] == "BambuStudio-99.00.00.01"

    def test_description_does_not_affect_application_metadata(self, tmp_path):
        out = tmp_path / "out.3mf"
        project = BambuProject(
            app_version="BambuStudio-99.00.00.01",
            description="<p>Project</p>",
        )
        project.save(str(out))
        with zipfile.ZipFile(out) as z:
            xml_bytes = z.read("3D/3dmodel.model")
        root = ET.fromstring(xml_bytes)
        ns = root.tag.split("}")[0] + "}" if "}" in root.tag else ""
        metadata = {
            m.get("name"): m.text for m in root.findall(f"{ns}metadata")
        }
        assert metadata["Application"] == "BambuStudio-99.00.00.01"
        assert metadata["Description"] == "<p>Project</p>"

    def test_default_app_version_uses_module_constant(self, tmp_path):
        out = tmp_path / "out.3mf"
        project = BambuProject()
        project.save(str(out))
        with zipfile.ZipFile(out) as z:
            xml_bytes = z.read("3D/3dmodel.model")
        root = ET.fromstring(xml_bytes)
        ns = root.tag.split("}")[0] + "}" if "}" in root.tag else ""
        metadata = {
            m.get("name"): m.text for m in root.findall(f"{ns}metadata")
        }
        assert metadata["Application"] == BAMBU_APPLICATION


def test_package_version_matches_pyproject():
    import re
    from pathlib import Path

    import bambu3mf

    pyproject = (Path(__file__).parents[1] / "pyproject.toml").read_text()
    expected = re.search(r'^version = "([^"]+)"', pyproject, re.M).group(1)
    assert bambu3mf.__version__ == expected
