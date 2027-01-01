from django.urls import reverse


def test_index_html(client, db):
    url = reverse('main:index')
    response = client.get(url)

    assert response.status_code == 200
    assert any(template.name == 'main/index.html' for template in response.templates)


def test_context_html(client, profile, db):
    url = reverse('main:index')
    response = client.get(url)
    context = response.context

    assert 'site_key' in context
    assert 'manifest_css' in context
    assert 'manifest_js' in context
    assert 'title' in context
    assert context['title'] == 'TestFirstName TestLastName - TestOccupation'
