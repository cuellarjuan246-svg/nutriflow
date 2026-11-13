from django import template
from django.utils.safestring import mark_safe

register = template.Library()


@register.filter
def peso(valor):
    """Formatea un número como pesos, ej: 89900 -> 89.900 (estilo del prototipo)."""
    try:
        entero = int(round(float(valor)))
    except (TypeError, ValueError):
        return valor
    return f'{entero:,}'.replace(',', '.')


def _es_beneficio(linea):
    return linea.strip().startswith(('•', '- '))


@register.filter
def intro(descripcion):
    """Parte inicial de la descripción, sin la lista de beneficios (líneas que empiezan con • o -)."""
    lineas = [l for l in (descripcion or '').splitlines() if l.strip()]
    return ' '.join(l.strip() for l in lineas if not _es_beneficio(l))


@register.filter
def beneficios(descripcion):
    """Lista de beneficios escritos en la descripción como líneas que empiezan con • o -."""
    return [l.strip().lstrip('•-').strip() for l in (descripcion or '').splitlines() if _es_beneficio(l)]


_ICONOS = {
    'dashboard': '<rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/>',
    'box': '<path d="M3 7l9-4 9 4-9 4-9-4z"/><path d="M3 7v10l9 4 9-4V7"/><path d="M12 11v10"/>',
    'tag': '<path d="M20.5 12.5l-8-8H4v8.5l8 8 8.5-8.5z"/><circle cx="7.5" cy="7.5" r="1.3"/>',
    'trending': '<polyline points="3 17 10 10 14 14 21 6"/><polyline points="15 6 21 6 21 12"/>',
    'logout': '<path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/><polyline points="16 17 21 12 16 7"/><line x1="21" y1="12" x2="9" y2="12"/>',
    'search': '<circle cx="11" cy="11" r="7"/><line x1="21" y1="21" x2="16.6" y2="16.6"/>',
    'cart': '<circle cx="9" cy="20" r="1.4"/><circle cx="18" cy="20" r="1.4"/><path d="M2 3h2l2.6 12.4a2 2 0 0 0 2 1.6h8.8a2 2 0 0 0 2-1.6L21 7H6"/>',
    'user': '<circle cx="12" cy="8" r="4"/><path d="M4 21c0-4.4 3.6-7 8-7s8 2.6 8 7"/>',
    'dollar': '<line x1="12" y1="2" x2="12" y2="22"/><path d="M17 6.5c0-1.9-2.2-3-5-3s-5 1.2-5 3 2.2 2.6 5 3 5 1.1 5 3-2.2 3-5 3-5-1.1-5-3"/>',
    'bag': '<path d="M6 8h12l1.2 12.2a2 2 0 0 1-2 2.1H6.8a2 2 0 0 1-2-2.1L6 8z"/><path d="M9 11V6a3 3 0 0 1 6 0v5"/>',
    'star': '<polygon points="12 2.5 15 9 22 10 16.8 14.7 18.2 21.5 12 18 5.8 21.5 7.2 14.7 2 10 9 9"/>',
    'edit': '<path d="M4 20h4L19.5 8.5a2.1 2.1 0 0 0-3-3L5.5 16.5 4 20z"/><line x1="14.5" y1="5.5" x2="18.5" y2="9.5"/>',
    'trash': '<polyline points="4 7 20 7"/><path d="M9 7V5a2 2 0 0 1 2-2h2a2 2 0 0 1 2 2v2"/><path d="M6 7l1 13a2 2 0 0 0 2 2h6a2 2 0 0 0 2-2l1-13"/>',
    'close': '<line x1="5" y1="5" x2="19" y2="19"/><line x1="19" y1="5" x2="5" y2="19"/>',
    'plus': '<line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/>',
    'alert': '<path d="M12 3L2 20h20L12 3z"/><line x1="12" y1="9.5" x2="12" y2="14"/><circle cx="12" cy="17" r="0.8" fill="currentColor" stroke="none"/>',
    'target': '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1" fill="currentColor" stroke="none"/>',
    'scan': '<path d="M4 7V5a1 1 0 0 1 1-1h2"/><path d="M4 17v2a1 1 0 0 0 1 1h2"/><path d="M20 7V5a1 1 0 0 0-1-1h-2"/><path d="M20 17v2a1 1 0 0 1-1 1h-2"/><line x1="4" y1="12" x2="20" y2="12"/>',
    'cash': '<rect x="2" y="6" width="20" height="12" rx="2"/><circle cx="12" cy="12" r="3"/>',
    'card': '<rect x="2" y="5" width="20" height="14" rx="2"/><line x1="2" y1="10" x2="22" y2="10"/>',
    'phone': '<rect x="7" y="2" width="10" height="20" rx="2"/><line x1="11" y1="18" x2="13" y2="18"/>',
    'chevron-down': '<polyline points="6 9 12 15 18 9"/>',
    'package-x': '<path d="M3 7l9-4 9 4-9 4-9-4z"/><path d="M3 7v10l9 4 9-4V7"/><path d="M12 11v10"/><line x1="9.5" y1="4" x2="14.5" y2="6.5"/>',
    'help': '<circle cx="12" cy="12" r="9"/><path d="M9.2 9a2.8 2.8 0 0 1 5.4.9c0 1.9-2.6 2-2.6 3.6"/><circle cx="12" cy="17" r="0.8" fill="currentColor" stroke="none"/>',
    'bolt': '<polygon points="13 2 4 14 11 14 10 22 20 10 13 10 13 2"/>',
    'check': '<polyline points="4 12.5 9.5 18 20 6"/>',
    'shield': '<path d="M12 3l8 3v6c0 4.5-3.4 8.2-8 9-4.6-.8-8-4.5-8-9V6l8-3z"/><polyline points="8.5 12 11 14.5 15.5 10"/>',
    'truck': '<rect x="2" y="6" width="12" height="10" rx="1"/><path d="M14 9h4l3 3.5V16h-7"/><circle cx="6.5" cy="17.5" r="1.8"/><circle cx="17.5" cy="17.5" r="1.8"/>',
    'clock': '<circle cx="12" cy="12" r="9"/><polyline points="12 7 12 12 15.5 14"/>',
    'leaf': '<path d="M5 19c0-8 5-14 15-14 0 10-6 15-14 15"/><path d="M5 19c3-4 6-6.5 10-8.5"/>',
    'fingerprint': '<path d="M12 3a8 8 0 0 0-8 8c0 3 1 5 2 7"/><path d="M12 3a8 8 0 0 1 8 8c0 2-0.3 3.6-0.8 5"/><path d="M8 11a4 4 0 0 1 8 0c0 3-1.5 5-1.5 8"/><path d="M12 11v2c0 3-1 5-2 7"/><path d="M15.5 11c0 4-1.5 6-2.3 9"/>',
}


@register.simple_tag
def icon(nombre, size=20, clase=''):
    contenido = _ICONOS.get(nombre, '')
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" class="icono {clase}" '
        f'width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" '
        f'stroke="currentColor" stroke-width="2" stroke-linecap="round" '
        f'stroke-linejoin="round">{contenido}</svg>'
    )
    return mark_safe(svg)
