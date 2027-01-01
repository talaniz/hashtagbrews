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


class InventoryBrowser(StaticLiveServerTestCase):
    def test_personal_stock(self):
        from pathlib import Path
        from selenium.webdriver.common.keys import Keys
        from selenium.webdriver.support.ui import Select

        from homebrewdatabase.tests.test_authorization import INGREDIENTS

        user = User.objects.create_user('morgan', password='Test-only porter 42')
        for _, model, _, _, fields in INGREDIENTS[1:]:
            model.objects.create(user=user, **fields)
        Hop.objects.create(user=user, name='Cascade', country='USA', comments='Citrus',
                           min_alpha_acid=4, max_alpha_acid=6)
        options = webdriver.ChromeOptions()
        options.add_argument('--headless')
        browser = webdriver.Chrome(options=options)
        self.addCleanup(browser.quit)
        wait = WebDriverWait(browser, 15)

        def visible(css):
            return wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, css)))

        def login():
            browser.get(self.live_server_url + reverse('login') + '?next=' + reverse('inventory'))
            visible('#id_username').send_keys(user.username)
            visible('#id_password').send_keys('Test-only porter 42', Keys.ENTER)
            visible('.stock')

        def fits():
            self.assertTrue(browser.execute_script(
                'return document.documentElement.scrollWidth <= arguments[0]', width))

        login()
        for tablet_width in (768, 991, 992):
            browser.execute_cdp_cmd('Emulation.setDeviceMetricsOverride', {
                'width': tablet_width, 'height': 900, 'deviceScaleFactor': 1, 'mobile': False,
            })
            browser.get(self.live_server_url + reverse('beerdb_main'))
            bar = visible('.navbar-fixed-top')
            heading = visible('#beerdb_header')
            self.assertLessEqual(bar.rect['y'] + bar.rect['height'], heading.rect['y'])
            self.assertTrue(visible('a[href="%s"]' % reverse('inventory')).is_displayed())
        browser.delete_all_cookies()

        for device, width, height in [('desktop', 1366, 900), ('mobile', 390, 844)]:
            with self.subTest(device=device):
                browser.execute_cdp_cmd('Emulation.setDeviceMetricsOverride', {
                    'width': width, 'height': height, 'deviceScaleFactor': 1,
                    'mobile': device == 'mobile',
                })
                login()
                self.assertIn('empty', visible('.no-stock').text)
                for kind in ('grain', 'yeast', 'hop'):
                    browser.get(self.live_server_url + reverse(kind + 's_list'))
                    link = visible('a[aria-label$="to inventory"]')
                    fits()
                    self.assertLessEqual(link.rect['x'] + link.rect['width'], width)
                visible('a[aria-label="Add Cascade to inventory"]').click()
                fits()
                visible('#id_quantity').send_keys('125.5')
                Select(visible('#id_unit')).select_by_value('g')
                visible('.panel-stock button').click()
                self.assertIn('125.5', visible('.amount').text)
                visible('#id_q').send_keys('Cascade', Keys.TAB)
                self.assertEqual(browser.switch_to.active_element.get_attribute('id'), 'id_kind')
                Select(visible('#id_kind')).select_by_value('grain')
                visible('.panel-stock button').click()
                self.assertIn('No matching stock', visible('.no-stock').text)
                Select(visible('#id_kind')).select_by_value('hop')
                visible('.panel-stock button').click()
                self.assertEqual(visible('article h2').text, 'Cascade')
                fits()
                if os.environ.get('BROWSER_SCREENSHOT'):
                    path = Path(os.environ['BROWSER_SCREENSHOT']).with_name(device + '.png')
                    self.assertTrue(browser.save_screenshot(str(path)))
                visible('.controls a').click()
                balance = visible('#id_quantity')
                balance.clear()
                balance.send_keys('1000000000')
                visible('.panel-stock button').click()
                visible('.errorlist')
                fits()
                visible('#id_quantity').clear()
                visible('#id_quantity').send_keys('42')
                visible('.panel-stock button').click()
                self.assertEqual(visible('.amount').text, '42 g')
                if device == 'mobile':
                    visible('.navbar-toggle').click()
                visible('form[action="/accounts/logout/"] button').click()
                wait.until(EC.url_to_be(self.live_server_url + reverse('index')))
                login()
                self.assertEqual(visible('.amount').text, '42 g')
                visible('.remove').click()
                visible('.no-stock')
                browser.delete_all_cookies()
