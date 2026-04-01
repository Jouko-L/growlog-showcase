# 🌱 Growlog Showcase

> Built as a real-world application to manage vineyard and plant data.
A lightweight vineyard and plant management tool built with Streamlit.

Growlog Showcase is a public portfolio version of a larger private plant and vineyard management application.

This repository demonstrates the core structure, selected CRUD features, and location visualization of the system while keeping more advanced business logic and product-specific functionality in a private repository.

---

## 🌐 Demo

Live demo coming soon. Run locally using the instructions below.

## 🚀 Quick start

Run the application locally:

```bash
# clone & run locally
git clone https://github.com/Jouko-L/growlog-showcase.git
cd growlog-showcase
pip install -r requirements.txt
python init_db.py
streamlit run app.py
```

---

## Overview

Growlog is designed to manage structured plant and vineyard data in a practical and scalable way. The showcase version focuses on the core features that best demonstrate the application architecture, data model, and usability.

This public version includes:

* grape variety management
* plant management
* location management
* area expansion tools
* grid-based location visualization

---

## Included features

### Varieties

* View saved varieties
* Add a new variety
* Edit variety information
* Delete a variety if it is not linked to plants

### Plants

* View saved plants
* Add an individual plant
* Edit plant information
* Delete a plant
* Link plants to varieties and locations

### Locations

* View saved locations by area
* Add a single location
* Create a new area automatically
* Expand an existing area with new rows or spots
* Edit saved locations
* Delete selected locations, rows, or an entire area
* Visualize areas in a grid view

---

## Excluded from the public version

The private product version includes more advanced and product-specific functionality that is intentionally not included in this public repository.

Examples of excluded or simplified features include:

* map-based plant positioning
* advanced domain-specific workflows
* broader import/export tools
* production data
* commercial feature set under development

---

## Tech stack

- Python (backend logic)
- Streamlit (UI)
- SQLite (database)
- Pandas (data handling)

---

## Project structure

```text
growlog-showcase/
├── app.py
├── database.py
├── init_db.py
├── requirements.txt
├── README.md
├── .gitignore
├── data/
│   └── .gitkeep
└── pages/
    ├── 1_Varieties.py
    ├── 2_Plants.py
    └── 3_Locations.py
```
---

## Why this project matters

This project demonstrates:

- practical CRUD application design
- relational data modeling with SQLite
- Streamlit-based UI development
- structured handling of linked data (plants, varieties, locations)
- real-world problem solving for agricultural use cases
- separation of public and private codebases (product vs showcase)

---

## Screenshots

Screenshots will be added here.

Planned views:

- Home page
- Varieties page
- Plants page
- Locations grid view

---

## Author

Jouko Lipponen  
GitHub: https://github.com/Jouko-L