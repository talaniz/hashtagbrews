from django import forms
from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_GET, require_http_methods, require_POST

from .models import Grain, Hop, Stock, Yeast


CATALOGUE = {'hop': Hop, 'grain': Grain, 'yeast': Yeast}


class BalanceForm(forms.ModelForm):
    class Meta:
        model = Stock
        fields = ['quantity', 'unit']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        packages = self.instance.kind == 'yeast'
        self.fields['unit'].choices = Stock.PACKAGES if packages else Stock.MASS
        self.fields['quantity'].widget.attrs.update(min='0', step='1' if packages else '0.001')

    def clean_quantity(self):
        value = self.cleaned_data['quantity']
        if value < 0:
            raise forms.ValidationError('Quantity cannot be negative.')
        if self.instance.kind == 'yeast' and value != value.to_integral_value():
            raise forms.ValidationError('Enter a whole number of packages.')
        return value


class Filters(forms.Form):
    q = forms.CharField(label='Ingredient', required=False, max_length=200,
                        widget=forms.TextInput(attrs={'placeholder': 'Search by name'}))
    kind = forms.ChoiceField(label='Type', required=False, choices=[('', 'All types')] + Stock.TYPES)


@login_required
@require_GET
def inventory(request):
    filters = Filters(request.GET)
    rows = request.user.stock.all()
    valid = filters.is_valid()
    if valid:
        if filters.cleaned_data['q']:
            rows = rows.filter(name__icontains=filters.cleaned_data['q'])
        if filters.cleaned_data['kind']:
            rows = rows.filter(kind=filters.cleaned_data['kind'])
    return render(request, 'homebrewdatabase/inventory.html', {
        'filters': filters, 'rows': rows if valid else rows.none(),
        'filtered': any(filters.cleaned_data.values()),
    }, status=200 if valid else 400)


def _balance(request, row):
    adding = row.pk is None
    form = BalanceForm(request.POST if request.method == 'POST' else None, instance=row)
    if request.method == 'POST' and form.is_valid():
        if adding:
            form.save()
        else:
            # Never recreate a concurrently removed entry on a stale edit.
            if not request.user.stock.filter(pk=row.pk).update(**form.cleaned_data):
                raise Http404
        return redirect('inventory')
    return render(request, 'homebrewdatabase/balance.html', {
        'form': form, 'row': row, 'adding': adding,
    })


@login_required
@require_http_methods(['GET', 'POST'])
def add(request, kind, pk):
    if kind not in CATALOGUE:
        raise Http404
    item = get_object_or_404(CATALOGUE[kind], pk=pk)
    return _balance(request, Stock(owner=request.user, kind=kind, source_id=item.pk, name=item.name))


@login_required
@require_http_methods(['GET', 'POST'])
def edit(request, pk):
    return _balance(request, get_object_or_404(request.user.stock, pk=pk))


@login_required
@require_POST
def remove(request, pk):
    get_object_or_404(request.user.stock, pk=pk).delete()
    return redirect('inventory')
