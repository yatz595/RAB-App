"""Backend API regression tests for RAB Otomatis"""
import os
import pytest
import requests
from dotenv import load_dotenv
from pathlib import Path

load_dotenv(Path(__file__).parent.parent / ".env")
BASE_URL = os.environ.get("REACT_APP_BACKEND_URL", "https://web-converter-61.preview.emergentagent.com").rstrip("/")

ADMIN_EMAIL = "admin@rab.com"
ADMIN_PASS = "admin123"


# ----------- Fixtures -----------
@pytest.fixture(scope="session")
def admin_token():
    r = requests.post(f"{BASE_URL}/api/auth/login", json={"email": ADMIN_EMAIL, "password": ADMIN_PASS})
    assert r.status_code == 200, f"Admin login failed: {r.status_code} {r.text}"
    return r.json()["access_token"]


@pytest.fixture(scope="session")
def admin_headers(admin_token):
    return {"Authorization": f"Bearer {admin_token}", "Content-Type": "application/json"}


@pytest.fixture(scope="session")
def estimator_token():
    # try register, then login
    email = "TEST_estimator@rab.com"
    requests.post(f"{BASE_URL}/api/auth/register", json={
        "email": email, "password": "test1234", "nama": "Test Estimator", "role": "estimator"
    })
    r = requests.post(f"{BASE_URL}/api/auth/login", json={"email": email, "password": "test1234"})
    if r.status_code != 200:
        pytest.skip("estimator login failed")
    return r.json()["access_token"]


# ----------- Health -----------
def test_root():
    r = requests.get(f"{BASE_URL}/api/")
    assert r.status_code == 200
    assert "RAB Otomatis" in r.json()["message"]


# ----------- Auth -----------
class TestAuth:
    def test_login_admin(self, admin_token):
        assert admin_token and len(admin_token) > 0

    def test_login_invalid(self):
        r = requests.post(f"{BASE_URL}/api/auth/login", json={"email": "x@x.com", "password": "x"})
        assert r.status_code == 401

    def test_register_new_user(self):
        email = f"TEST_reg_{os.urandom(3).hex()}@rab.com"
        r = requests.post(f"{BASE_URL}/api/auth/register", json={
            "email": email, "password": "pass1234", "nama": "Reg User", "role": "estimator"
        })
        assert r.status_code == 200, r.text
        data = r.json()
        assert data["email"] == email
        assert data["role"] == "estimator"

    def test_get_me(self, admin_headers):
        r = requests.get(f"{BASE_URL}/api/auth/me", headers=admin_headers)
        assert r.status_code == 200
        assert r.json()["email"] == ADMIN_EMAIL

    def test_get_users_admin_only(self, admin_headers):
        r = requests.get(f"{BASE_URL}/api/auth/users", headers=admin_headers)
        assert r.status_code == 200
        assert isinstance(r.json(), list)

    def test_no_token_unauthorized(self):
        r = requests.get(f"{BASE_URL}/api/auth/me")
        assert r.status_code in (401, 403)


# ----------- Master Data -----------
class TestMasterData:
    def test_get_bahan(self, admin_headers):
        r = requests.get(f"{BASE_URL}/api/master/bahan", headers=admin_headers)
        assert r.status_code == 200
        data = r.json()
        assert isinstance(data, list)
        assert len(data) >= 300, f"Expected ~370 bahan, got {len(data)}"

    def test_get_upah(self, admin_headers):
        r = requests.get(f"{BASE_URL}/api/master/upah", headers=admin_headers)
        assert r.status_code == 200
        data = r.json()
        assert len(data) >= 30, f"Expected ~36 upah, got {len(data)}"

    def test_get_hsp(self, admin_headers):
        r = requests.get(f"{BASE_URL}/api/master/hsp", headers=admin_headers)
        assert r.status_code == 200
        data = r.json()
        assert len(data) >= 400, f"Expected ~417 hsp, got {len(data)}"

    def test_get_hsp_categories(self, admin_headers):
        r = requests.get(f"{BASE_URL}/api/master/hsp/categories", headers=admin_headers)
        assert r.status_code == 200
        assert "categories" in r.json()
        assert len(r.json()["categories"]) > 0

    def test_create_update_delete_bahan(self, admin_headers):
        payload = {"nama": "TEST_Bahan", "satuan": "kg", "harga": 1000, "keterangan": ""}
        r = requests.post(f"{BASE_URL}/api/master/bahan", json=payload, headers=admin_headers)
        assert r.status_code == 200, r.text
        bahan_id = r.json()["id"]
        # update
        payload["harga"] = 1500
        r = requests.put(f"{BASE_URL}/api/master/bahan/{bahan_id}", json=payload, headers=admin_headers)
        assert r.status_code == 200
        # delete
        r = requests.delete(f"{BASE_URL}/api/master/bahan/{bahan_id}", headers=admin_headers)
        assert r.status_code == 200


# ----------- Project flow -----------
@pytest.fixture(scope="class")
def project_id(admin_headers):
    payload = {
        "nama_proyek": "TEST_Proyek",
        "lokasi": "Jakarta",
        "pemilik": "Test Owner",
        "nilai_kontrak": 100000000,
        "status": "draft"
    }
    r = requests.post(f"{BASE_URL}/api/projects", json=payload, headers=admin_headers)
    assert r.status_code == 200, r.text
    pid = r.json()["id"]
    yield pid
    requests.delete(f"{BASE_URL}/api/projects/{pid}", headers=admin_headers)


class TestProjects:
    def test_create_and_get(self, admin_headers, project_id):
        r = requests.get(f"{BASE_URL}/api/projects/{project_id}", headers=admin_headers)
        assert r.status_code == 200
        assert r.json()["nama_proyek"] == "TEST_Proyek"

    def test_list_projects(self, admin_headers):
        r = requests.get(f"{BASE_URL}/api/projects", headers=admin_headers)
        assert r.status_code == 200
        assert isinstance(r.json(), list)

    def test_update_project(self, admin_headers, project_id):
        payload = {
            "nama_proyek": "TEST_Proyek_Updated",
            "lokasi": "Bandung",
            "pemilik": "Owner",
            "status": "active"
        }
        r = requests.put(f"{BASE_URL}/api/projects/{project_id}", json=payload, headers=admin_headers)
        assert r.status_code == 200
        g = requests.get(f"{BASE_URL}/api/projects/{project_id}", headers=admin_headers).json()
        assert g["nama_proyek"] == "TEST_Proyek_Updated"

    def test_volume_save_and_get(self, admin_headers, project_id):
        payload = {
            "kategori": "Pekerjaan Persiapan",
            "items": [{
                "item_pekerjaan": "Pembersihan",
                "panjang": 10, "lebar": 5, "tinggi": 1, "jumlah": 1,
                "satuan": "m2", "volume": 50, "keterangan": ""
            }]
        }
        r = requests.post(f"{BASE_URL}/api/projects/{project_id}/volume", json=payload, headers=admin_headers)
        assert r.status_code == 200, r.text
        r2 = requests.get(f"{BASE_URL}/api/projects/{project_id}/volume", headers=admin_headers)
        assert r2.status_code == 200
        assert len(r2.json()) >= 1

    def test_rab_save_and_get(self, admin_headers, project_id):
        payload = {
            "kategori": "Pekerjaan Persiapan",
            "items": [{
                "no": 1, "item_pekerjaan": "Pembersihan", "uraian": "Lokasi",
                "kode_analisa": "A.1", "satuan": "m2",
                "volume": 50, "harga_satuan": 20000, "jumlah_harga": 1000000
            }]
        }
        r = requests.post(f"{BASE_URL}/api/projects/{project_id}/rab", json=payload, headers=admin_headers)
        assert r.status_code == 200, r.text
        r2 = requests.get(f"{BASE_URL}/api/projects/{project_id}/rab", headers=admin_headers)
        assert r2.status_code == 200
        assert len(r2.json()) >= 1
        assert r2.json()[0]["subtotal"] == 1000000

    def test_rekapitulasi(self, admin_headers, project_id):
        r = requests.get(f"{BASE_URL}/api/projects/{project_id}/rekapitulasi", headers=admin_headers)
        assert r.status_code == 200
        data = r.json()
        assert "items" in data and "total" in data and "ppn" in data and "grand_total" in data
        assert data["total"] == 1000000
        assert round(data["ppn"], 2) == round(1000000 * 0.11, 2)
        assert round(data["grand_total"], 2) == round(1000000 * 1.11, 2)

    def test_export_excel(self, admin_headers, project_id):
        r = requests.get(f"{BASE_URL}/api/projects/{project_id}/export/excel", headers=admin_headers)
        assert r.status_code == 200
        assert "spreadsheet" in r.headers.get("content-type", "")
        assert len(r.content) > 1000

    def test_export_pdf(self, admin_headers, project_id):
        r = requests.get(f"{BASE_URL}/api/projects/{project_id}/export/pdf", headers=admin_headers)
        assert r.status_code == 200
        assert "pdf" in r.headers.get("content-type", "")
        assert r.content[:4] == b"%PDF"


# ----------- Role-based access -----------
class TestRBAC:
    def test_estimator_cannot_create_master(self, estimator_token):
        headers = {"Authorization": f"Bearer {estimator_token}", "Content-Type": "application/json"}
        r = requests.post(f"{BASE_URL}/api/master/bahan",
                          json={"nama": "X", "satuan": "kg", "harga": 1, "keterangan": ""},
                          headers=headers)
        assert r.status_code == 403

    def test_estimator_cannot_list_users(self, estimator_token):
        headers = {"Authorization": f"Bearer {estimator_token}"}
        r = requests.get(f"{BASE_URL}/api/auth/users", headers=headers)
        assert r.status_code == 403
