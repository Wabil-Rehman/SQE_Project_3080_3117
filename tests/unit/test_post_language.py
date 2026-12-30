"""Language detection for new posts and the Translate link."""

SPANISH = "Hoy hace un día muy bonito y vamos a pasear por el parque con los niños"
ENGLISH = "The weather is lovely today and we are going for a walk in the park"


class TestPostLanguage:

    def test_post_in_another_language_offers_a_translation(self, client, logged_in_user):
        page = client.post("/index", data={"post": SPANISH}, follow_redirects=True)
        assert ">Translate</a>" in page.text

    def test_post_in_the_readers_language_does_not(self, client, logged_in_user):
        page = client.post("/index", data={"post": ENGLISH}, follow_redirects=True)
        assert ENGLISH in page.text
        assert ">Translate</a>" not in page.text

    def test_post_without_words_is_accepted(self, client, logged_in_user):
        page = client.post("/index", data={"post": "12345 !!!"}, follow_redirects=True)
        assert "Your post is now live!" in page.text
        assert ">Translate</a>" not in page.text

    def test_translation_without_a_service_key_explains_why(self, client, logged_in_user):
        response = client.post("/translate", json={
            "text": "hola", "source_language": "es", "dest_language": "en"})
        assert response.get_json() == {
            "text": "Error: the translation service is not configured."}
