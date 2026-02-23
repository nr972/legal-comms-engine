class TestListCommunications:
    def _generate(self, client, comm_type="breach_cure_notice", author="Jane Smith"):
        fields_map = {
            "breach_cure_notice": {
                "counterparty": "Acme Corp",
                "breach_description": "Test breach",
                "cure_period": "30 days",
                "remediation_steps": ["Fix it"],
            },
            "legal_hold_notice": {
                "matter_name": "Smith v. Co",
                "scope": "All docs",
                "custodian_instructions": "Preserve all",
            },
        }
        return client.post(
            "/communications/generate",
            json={
                "communication_type": comm_type,
                "fields": fields_map[comm_type],
                "author": author,
            },
        )

    def test_list_empty(self, client):
        resp = client.get("/communications")
        assert resp.status_code == 200
        data = resp.json()
        assert data["total"] == 0
        assert data["items"] == []

    def test_list_after_generation(self, client):
        self._generate(client)
        resp = client.get("/communications")
        assert resp.status_code == 200
        data = resp.json()
        assert data["total"] == 1
        assert data["items"][0]["communication_type"] == "breach_cure_notice"

    def test_filter_by_type(self, client):
        self._generate(client, "breach_cure_notice")
        self._generate(client, "legal_hold_notice")
        resp = client.get("/communications?communication_type=breach_cure_notice")
        data = resp.json()
        assert data["total"] == 1
        assert data["items"][0]["communication_type"] == "breach_cure_notice"

    def test_filter_by_status(self, client):
        self._generate(client)
        resp = client.get("/communications?status=draft")
        assert resp.json()["total"] == 1
        resp = client.get("/communications?status=sent")
        assert resp.json()["total"] == 0

    def test_filter_by_author(self, client):
        self._generate(client, author="Jane Smith")
        self._generate(client, author="John Doe")
        resp = client.get("/communications?author=Jane")
        assert resp.json()["total"] == 1

    def test_search(self, client):
        self._generate(client)
        resp = client.get("/communications?search=Acme")
        assert resp.json()["total"] == 1
        resp = client.get("/communications?search=Nonexistent")
        assert resp.json()["total"] == 0

    def test_pagination(self, client):
        for _ in range(3):
            self._generate(client)
        resp = client.get("/communications?limit=2&skip=0")
        data = resp.json()
        assert data["total"] == 3
        assert len(data["items"]) == 2

        resp = client.get("/communications?limit=2&skip=2")
        data = resp.json()
        assert len(data["items"]) == 1


class TestUpdateStatus:
    def test_update_status(self, client):
        gen = client.post(
            "/communications/generate",
            json={
                "communication_type": "breach_cure_notice",
                "fields": {
                    "counterparty": "Test",
                    "breach_description": "Test",
                    "cure_period": "30 days",
                    "remediation_steps": ["Fix"],
                },
                "author": "Tester",
            },
        )
        comm_id = gen.json()["id"]

        resp = client.patch(f"/communications/{comm_id}/status?status=sent")
        assert resp.status_code == 200
        assert resp.json()["status"] == "sent"

    def test_update_nonexistent(self, client):
        resp = client.patch("/communications/fake-id/status?status=sent")
        assert resp.status_code == 404

    def test_invalid_status(self, client):
        resp = client.patch("/communications/fake-id/status?status=invalid")
        assert resp.status_code == 422
