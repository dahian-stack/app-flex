# MEDIAPRO Móvil (app_flex)

App móvil hecha con **Flet** (Python) para el sistema MEDIAPRO. No tiene base de datos propia:
consume la API v1 del proyecto Laravel en producción.

- API: https://imagenescreativas.online/api/v1
- Proyecto web / API (Laravel): https://github.com/dahian-stack/laravel-desempe-o

## Funcionalidades
- Inicio y cierre de sesión con token (la sesión se mantiene al reabrir la app).
- Menú según el rol (admin / cliente).
- Producciones: listado con paginación, búsqueda, filtros y columnas ordenables; crear, editar y eliminar.
- Clientes (entidad de clasificación): crear, editar, eliminar y gráfico de producciones por cliente.
- Dashboard con totales y gráficos (PieChart, BarChart, LineChart).
- Alertas (regla de negocio): presupuesto cerca del límite o fecha de fin vencida.
- Departamentos de Colombia (API pública consumida a través de la API del proyecto).
- Tema claro y oscuro.

## Estructura
main.py, config.py, models.py, validators.py,
services/ (api_client.py y un servicio por entidad), ui/screens/, ui/components.py

## Usuarios de prueba
Los mismos del proyecto Laravel (ver su README): [administrador] y [cliente].

## Ejecutar
pip install "flet[all]"
flet run

## APK
Se genera automáticamente con GitHub Actions (pestaña Actions → Artifacts → app-apk).