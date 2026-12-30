"""Browser acceptance for the supported runtime, using disposable services."""
import os

from django.contrib.auth.models import User
from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.urls import reverse
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from homebrewdatabase.models import Hop


class BrowserAcceptance(StaticLiveServerTestCase):
    def test_login_add_hop_and_logout(self):
        user = User.objects.create_user('brewer', password='Test-only porter 42')
        options = webdriver.ChromeOptions()
        options.add_argument('--headless')
        options.add_argument('--window-size=1440,960')
        browser = webdriver.Chrome(options=options)
        self.addCleanup(browser.quit)
        wait = WebDriverWait(browser, 15)

        def visible(selector):
            return wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, selector)))

        catalog = self.live_server_url + reverse('hops_list')
        browser.get(self.live_server_url + reverse('login') + '?next=' + reverse('hops_list'))
        visible('#id_username').send_keys(user.username)
        visible('#id_password').send_keys('Test-only porter 42')
        visible('form[action="/accounts/login/"] button').click()
        wait.until(EC.url_to_be(catalog))
        visible('#add_hops').click()
        for field, value in [('name', 'Cascade'), ('min_alpha_acid', '4'),
                             ('max_alpha_acid', '6'), ('comments', 'Citrus')]:
            visible('#addhops [name="%s"]' % field).send_keys(value)
        visible('#addhops button[type=submit]').click()
        wait.until(EC.text_to_be_present_in_element((By.ID, 'list_table'), 'Cascade'))
        self.assertTrue(Hop.objects.filter(name='Cascade', user=user).exists())
        visible('#query').send_keys('absent')
        visible('#search-submit').click()
        self.assertIn('No ingredients found', visible('[role=status]').text)
        visible('#query').clear()
        visible('#query').send_keys('citrus')
        visible('#search-submit').click()
        wait.until(EC.url_to_be(catalog + '?query=citrus'))
        wait.until(EC.text_to_be_present_in_element((By.ID, 'list_table'), 'Cascade'))
        if os.environ.get('BROWSER_SCREENSHOT'):
            self.assertTrue(browser.save_screenshot(os.environ['BROWSER_SCREENSHOT']))
        visible('form[action="/accounts/logout/"] button').click()
        wait.until(EC.url_to_be(self.live_server_url + reverse('index')))
        browser.get(catalog)
        self.assertIn('Cascade', visible('#list_table').text)
        self.assertFalse(browser.find_elements(By.ID, 'add_hops'))
        self.assertFalse(browser.find_elements(By.CSS_SELECTOR, '#list_table a'))
