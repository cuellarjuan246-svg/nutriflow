# NutriFlow 💪

Tienda en línea de suplementos deportivos, construida con Django. Proyecto desarrollado como práctica SENA.

🔗 **Sitio en producción:** https://nutriflow-vwpq.onrender.com

## Descripción general

NutriFlow permite a clientes explorar un catálogo de productos (proteínas, creatinas, pre-entrenos, vitaminas, aminoácidos), agregarlos al carrito y completar una compra. Incluye paneles separados para administrador y vendedor, con gestión de productos, categorías, inventario, ventas y reportes.

## Roles

- **Cliente**: registro/login, catálogo, carrito, compras, historial de pedidos.
- **Vendedor**: venta rápida en mostrador, consulta de ventas del día, gestión de clientes.
- **Administrador**: gestión de productos/categorías/inventario, reportes, dashboard de ganancias.

## Stack tecnológico

- **Backend**: Python, Django 6
- **Base de datos**: PostgreSQL (Neon) en producción
- **Frontend**: HTML, CSS, templates de Django
- **Autenticación**: WebAuthn (biometría) + código por correo (Brevo)
- **Despliegue**: Render (`gunicorn` + `whitenoise`)

## Estructura del proyecto

Cada app de Django vive en su propia carpeta (`app_productos`, `app_usuarios`, `app_carrito`, `app_ventas`, `app_vendedor`, `app_administrador`, `app_inventario`, `app_reportes`, `app_promociones`, `app_categorias`, `app_clientes`, `app_pagos`, `app_inicio`).

## Correr el proyecto localmente

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Copia `.env.example` a `.env` y completa las variables necesarias (base de datos, claves de correo, etc.).

## Seguimiento del proyecto

Las historias de usuario se gestionan como [Issues](../../issues) de este repositorio y en el [Project "NutriFlow · Requerimientos"](../../projects).

## Autor

- Juan Pablo Cuellar
