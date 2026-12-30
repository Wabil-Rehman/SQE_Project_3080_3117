"""UI tests for the Older and Newer links (25 entries per page)."""
from tests.support.known_bug import known_bug


class TestPagination:

    def test_older_and_newer_links_on_home(self, seeder, home_page, logged_in_account):
        posts = seeder.create_posts(logged_in_account, [f"post {n}" for n in range(1, 27)])
        home_page.open()
        first_page = home_page.post_texts()
        assert len(first_page) == 25

        home_page.show_older()
        assert sorted(first_page + home_page.post_texts()) == sorted(posts)

        home_page.show_newer()
        assert home_page.post_texts() == first_page

    @known_bug("BUG-01", "the Older and Newer links in the inbox do nothing")
    def test_older_link_in_the_inbox(
            self, seeder, messages_page, logged_in_account, other_account):
        messages = seeder.send_messages(
            other_account, logged_in_account, [f"message {n}" for n in range(1, 27)])
        messages_page.open()
        first_page = messages_page.message_texts()

        messages_page.show_older()
        assert sorted(first_page + messages_page.message_texts()) == sorted(messages)
