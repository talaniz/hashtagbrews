from django.conf import settings
from django.urls import reverse
from django.db import models


class Hop(models.Model):
    """Class representing a hops profile."""

    # This allows for customizing the user model later, the AUTH_USER_MODEL just
    # needs to be defined in settings.py
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,)
    name = models.CharField(max_length=200, default='')
    min_alpha_acid = models.DecimalField(max_digits=4, decimal_places=2)
    max_alpha_acid = models.DecimalField(max_digits=4, decimal_places=2)

    # Country codes for origin (as defined by http://countrycode.org)
    AUSTRALIA = 'AUS'
    CANADA = 'CAN'
    CHINA = 'CHN'
    CZECH_REPUBLIC = 'CZE'
    FRANCE = 'FRA'
    GERMANY = 'DEU'
    NEW_ZEALAND = 'NZL'
    POLAND = 'POL'
    UNITED_KINGDOM = 'GBR'
    UNITED_STATES = 'USA'

    COUNTRY_CODES = (
        (AUSTRALIA, 'Australia'),
        (CANADA, 'Canada'),
        (CHINA, 'China'),
        (CZECH_REPUBLIC, 'Czech Republic'),
        (FRANCE, 'France'),
        (GERMANY, 'Germany'),
        (NEW_ZEALAND, 'New Zealand'),
        (POLAND, 'Poland'),
        (UNITED_KINGDOM, 'United Kingdom'),
        (UNITED_STATES, 'United States'),
    )

    country = models.CharField(max_length=3,
                               choices=COUNTRY_CODES,
                               default=UNITED_STATES
                               )

    comments = models.TextField(default='')

    def get_absolute_url(self):
        return reverse('updatehops', kwargs={'pk': self.id})


class Grain(models.Model):
    """Class representing the general profile of a malt."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, )
    name = models.CharField(max_length=200, default='')
    degrees_lovibond = models.DecimalField("Degrees (L)", max_digits=5, decimal_places=2)
    specific_gravity = models.DecimalField(max_digits=6, decimal_places=3)

    GRAIN = 'GRN'
    LIQUID_EXTRACT = 'LME'
    DRY_EXTRACT = 'DME'
    ADJUNCT = 'ADJ'

    MALT_FORMS = (
        (GRAIN, 'Grain'),
        (LIQUID_EXTRACT, 'Liquid Malt Extract'),
        (DRY_EXTRACT, 'Dry Malt Extract'),
        (ADJUNCT, 'Adjuncts'),
    )

    grain_type = models.CharField(max_length=3,
                                 choices=MALT_FORMS,
                                 default=LIQUID_EXTRACT)

    comments = models.TextField(default='')


class Yeast(models.Model):
    """Class representing a yeast profile."""

    # YEAST_LAB_CHOICES
    BREWFERM = 'Brewferm'
    BREWTEK = 'Brewtek'
    COOPERS = 'Coopers'
    DANSTAR = 'Danstar'
    DCL_FERMENTIS = 'DCL/Fermentis'
    DORIC = 'Doric'
    EAST_COAST_YEAST = 'East Coast Yeast'
    EDME = 'Edme'
    GLENBREW = 'Glenbrew'
    LALLEMEND = 'Lallemend'
    MUNTON_FISON = 'Munton Fison'
    RED_STAR = 'Red Star'
    WHITE_LABS = 'White Labs'
    WYEAST = 'Wyeast'
    WYLABS = 'Wylabs'
    YEAST_BAY = 'Yeast Bay'

    # YEAST_TYPE_CHOICES
    ALE = 'Ale'
    CHAMPAGNE = 'Champagne'
    LAGER = 'Lager'
    SAISON = 'Saison'
    WHEAT = 'Wheat'
    WINE = 'Wine'

    # YEAST_FORM_CHOICES
    LIQUID = 'Liquid'
    DRY = 'Dry'

    # YEAST_FLOCCULATION_CHOICES
    LOW = 'Low'
    MEDIUM = 'Medium'
    HIGH = 'High'
    VERY_HIGH = 'Very High'

    YEAST_LAB_CHOICES = (
        (BREWFERM, 'Brewferm'),
        (BREWTEK, 'Brewtek'),
        (COOPERS, 'Coopers'),
        (DANSTAR, 'Danstar'),
        (DCL_FERMENTIS, 'DCL/Fermentis'),
        (DORIC, 'Doric'),
        (EAST_COAST_YEAST, 'East Coast Yeast'),
        (EDME, 'Edme'),
        (GLENBREW, 'Glenbrew'),
        (LALLEMEND, 'Lallemend'),
        (MUNTON_FISON, 'Munton Fison'),
        (RED_STAR, 'Red Star'),
        (WHITE_LABS, 'White Labs'),
        (WYEAST, 'Wyeast'),
        (WYLABS, 'Wylabs'),
        (YEAST_BAY, 'The Yeast Bay'),
    )

    YEAST_TYPE_CHOICES = (
        (ALE, 'Ale'),
        (CHAMPAGNE, 'Champagne'),
        (LAGER, 'Lager'),
        (SAISON, 'Saison'),
        (WHEAT, 'Wheat'),
        (WINE, 'Wine'),
    )

    YEAST_FORM_CHOICES = (
        (LIQUID, 'Liquid'),
        (DRY, 'Dry'),
    )

    YEAST_FLOCCULATION_CHOICES = (
        (LOW, 'Low'),
        (MEDIUM, 'Medium'),
        (HIGH, 'High'),
        (VERY_HIGH, 'Very high'),
    )

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, )
    name = models.CharField(max_length=200, unique=True)
    lab = models.CharField(max_length=20, choices=YEAST_LAB_CHOICES, default=WYLABS)
    yeast_type = models.CharField(max_length=15, choices=YEAST_TYPE_CHOICES, default=ALE)
    yeast_form = models.CharField(max_length=10, choices=YEAST_FORM_CHOICES, default=LIQUID)
    min_temp = models.IntegerField()
    max_temp = models.IntegerField()
    attenuation = models.IntegerField()
    flocculation = models.CharField(max_length=15, choices=YEAST_FLOCCULATION_CHOICES, default=MEDIUM)
    comments = models.TextField()

    def __unicode__(self):
        return self.name


class Stock(models.Model):
    """One private supply, independent of subsequent catalogue changes."""

    TYPES = [('hop', 'Hops'), ('grain', 'Grain'), ('yeast', 'Yeast')]
    MASS = [('g', 'Grams'), ('kg', 'Kilograms'), ('oz', 'Ounces'), ('lb', 'Pounds')]
    PACKAGES = [('pack', 'Packages')]

    owner = models.ForeignKey(settings.AUTH_USER_MODEL, related_name='stock',
                              on_delete=models.CASCADE)
    kind = models.CharField(max_length=5, choices=TYPES)
    source_id = models.PositiveIntegerField()
    name = models.CharField(max_length=200)
    quantity = models.DecimalField(max_digits=12, decimal_places=3)
    unit = models.CharField(max_length=4, choices=MASS + PACKAGES)

    class Meta:
        ordering = ['name', 'pk']
        constraints = [
            models.CheckConstraint(
                condition=models.Q(quantity__gte=0, quantity__lte='999999999.999'),
                name='stock_balance_range',
            ),
            models.CheckConstraint(
                condition=(
                    models.Q(kind__in=['hop', 'grain'], unit__in=['g', 'kg', 'oz', 'lb'])
                    | models.Q(kind='yeast', unit='pack', quantity=models.functions.Floor('quantity'))
                ),
                name='stock_compatible_units',
            ),
        ]
