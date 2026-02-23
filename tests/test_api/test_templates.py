class TestListTemplates:
    def test_returns_all_types(self, client):
        resp = client.get("/templates")
        assert resp.status_code == 200
        data = resp.json()
        assert len(data) == 7
        type_keys = {t["type_key"] for t in data}
        assert "breach_cure_notice" in type_keys
        assert "privacy_incident_notification" in type_keys
        assert "board_executive_update" in type_keys

    def test_template_has_required_fields(self, client):
        resp = client.get("/templates")
        for template in resp.json():
            assert "type_key" in template
            assert "display_name" in template
            assert "description" in template


class TestGetTemplateSchema:
    def test_valid_type(self, client):
        resp = client.get("/templates/breach_cure_notice/schema")
        assert resp.status_code == 200
        data = resp.json()
        assert data["type_key"] == "breach_cure_notice"
        schema = data["json_schema"]
        assert "counterparty" in schema["properties"]
        assert "remediation_steps" in schema["properties"]

    def test_invalid_type(self, client):
        resp = client.get("/templates/nonexistent/schema")
        assert resp.status_code == 422

    def test_all_types_have_schemas(self, client):
        templates = client.get("/templates").json()
        for template in templates:
            resp = client.get(f"/templates/{template['type_key']}/schema")
            assert resp.status_code == 200
            schema = resp.json()["json_schema"]
            assert "properties" in schema
            assert len(schema["properties"]) > 0
