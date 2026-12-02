from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys

from list.models import Pokemon


class PokemonBrowserTests(StaticLiveServerTestCase):
    @classmethod
    def setUpClass(cls):
        # Start Django's test server and headless Chrome browser
        super().setUpClass()
        chromeOptions = Options()
        chromeOptions.add_argument("--headless=new")
        chromeOptions.add_argument("--no-sandbox")
        chromeOptions.add_argument("--disable-dev-shm-usage")
        cls.browser = webdriver.Chrome(options=chromeOptions)

    @classmethod
    def tearDownClass(cls):
        # Close Chrome and stop test server
        cls.browser.quit()
        super().tearDownClass()

    def createPokemon(self, pokedexId, name):
        # Create local pokemon
        return Pokemon.objects.create(pokedex_id=pokedexId, name=name)

    def testHomePageLoadsAndPaginates(self):
        # Arrange: create 21 Pokémon
        for pokedexId in range(1, 22):
            self.createPokemon(pokedexId, f"Pokemon {pokedexId}")

        # Act: first page
        self.browser.get(self.live_server_url)

        # Assert
        firstPageNames = self.browser.find_elements(
            By.CSS_SELECTOR,
            ".pokemon-name",
        )
        self.assertIn(
            "Le grand Pokédex", # Correct title
            self.browser.find_element(By.TAG_NAME, "h1").text,
        )
        self.assertEqual(len(firstPageNames), 20) # correct number
        self.assertEqual(firstPageNames[0].text, "Pokemon 1")

        # Act: second page
        nextPageLink = self.browser.find_element(
            By.CSS_SELECTOR,
            '.pagination a[href="?page=2"]',
        )
        nextPageLink.click()

        # Assert
        secondPageNames = self.browser.find_elements(
            By.CSS_SELECTOR,
            ".pokemon-name",
        )
        self.assertIn("?page=2", self.browser.current_url) # Correct url
        self.assertEqual(len(secondPageNames), 1) # correct number
        self.assertEqual(secondPageNames[0].text, "Pokemon 21") # correct name

    def testSearchOpensPokemonDetail(self):
        # Arrange: add pokémon
        self.createPokemon(25, "pikachu")

        # Act
        self.browser.get(self.live_server_url)
        searchInput = self.browser.find_element(By.ID, "search")
        searchInput.send_keys("pika")
        searchInput.send_keys(Keys.ENTER) # Search
        self.browser.find_element(By.CSS_SELECTOR, ".pokemon-link").click()

        # Assert: Find Pikachu
        self.assertEqual(
            self.browser.find_element(
                By.CSS_SELECTOR,
                ".pokemon-portrait h1",
            ).text,
            "Pikachu",
        )
