def campos_faltantes(campos):
    """
    campos: lista de tuplas (etiqueta, valor).
    Devuelve la lista de etiquetas cuyo valor viene vacío (None, '' o solo espacios).
    """
    faltantes = []
    for etiqueta, valor in campos:
        if valor is None:
            faltantes.append(etiqueta)
        elif isinstance(valor, str) and not valor.strip():
            faltantes.append(etiqueta)
    return faltantes


def mensaje_campos_faltantes(faltantes):
    """Arma el mensaje emergente nombrando el/los campo(s) vacío(s)."""
    if len(faltantes) == 1:
        return f'El campo "{faltantes[0]}" es obligatorio y no puede estar vacío.'
    nombres = ', '.join(f'"{f}"' for f in faltantes)
    return f'Los siguientes campos son obligatorios y no pueden estar vacíos: {nombres}.'
