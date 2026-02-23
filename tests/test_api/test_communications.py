class TestGenerateCommunication:
    def test_generate_breach_cure(self, client):
        resp = client.post(
            "/communications/generate",
            json={
                "communication_type": "breach_cure_notice",
                "fields": {
                    "counterparty": "Acme Corp",
                    "breach_description": "Failure to deliver under Section 4.2",
                    "cure_period": "30 days",
                    "remediation_steps": ["Deliver outstanding items", "Provide status report"],
                },
                "author": "Jane Smith",
            },
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["communication_type"] == "breach_cure_notice"
        assert data["recipient"] == "Acme Corp"
        assert data["author"] == "Jane Smith"
        assert data["status"] == "draft"
        assert data["download_url"].startswith("/communications/")

    def test_generate_legal_hold(self, client):
        resp = client.post(
            "/communications/generate",
            json={
                "communication_type": "legal_hold_notice",
                "fields": {
                    "matter_name": "Smith v. Company",
                    "scope": "All communications with Smith from Jan 2025",
                    "custodian_instructions": "Do not delete any relevant documents",
                },
                "author": "Legal Department",
            },
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["communication_type"] == "legal_hold_notice"

    def test_generate_invalid_type(self, client):
        resp = client.post(
            "/communications/generate",
            json={
                "communication_type": "nonexistent",
                "fields": {},
                "author": "Test",
            },
        )
        assert resp.status_code == 422

    def test_generate_missing_fields(self, client):
        resp = client.post(
            "/communications/generate",
            json={
                "communication_type": "breach_cure_notice",
                "fields": {"counterparty": "Acme Corp"},
                "author": "Test",
            },
        )
        assert resp.status_code == 422

    def test_download_generated_file(self, client):
        gen_resp = client.post(
            "/communications/generate",
            json={
                "communication_type": "breach_cure_notice",
                "fields": {
                    "counterparty": "Test Corp",
                    "breach_description": "Test breach",
                    "cure_period": "15 days",
                    "remediation_steps": ["Fix it"],
                },
                "author": "Tester",
            },
        )
        assert gen_resp.status_code == 200
        comm_id = gen_resp.json()["id"]

        dl_resp = client.get(f"/communications/{comm_id}/download")
        assert dl_resp.status_code == 200
        assert "application/vnd.openxmlformats" in dl_resp.headers["content-type"]

    def test_download_nonexistent(self, client):
        resp = client.get("/communications/nonexistent-id/download")
        assert resp.status_code == 404
