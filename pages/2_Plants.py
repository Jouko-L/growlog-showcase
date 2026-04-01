import streamlit as st
from datetime import date

from database import get_connection

st.title("Plants")

mode = st.radio(
    "Select action",
    [
        "Saved plants",
        "Add plant",
        "Edit plant",
        "Delete plant",
    ],
    horizontal=True,
)


def get_varieties():
    """Fetch all grape varieties for plant forms."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name FROM grape_varieties ORDER BY name")
    rows = cursor.fetchall()
    conn.close()
    return rows


def get_locations():
    """Fetch all saved planting locations."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT id, area, row_name, spot, place_type
        FROM locations
        ORDER BY area, row_name, CAST(spot AS INTEGER)
        """
    )
    rows = cursor.fetchall()
    conn.close()
    return rows


def get_plants():
    """Fetch all plants with joined variety and location information."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT
            plants.id,
            plants.plant_code,
            plants.variety_id,
            plants.clone_name,
            plants.rootstock,
            plants.planting_year,
            plants.location_id,
            plants.status,
            plants.notes,
            plants.purchase_place,
            plants.purchase_date,
            grape_varieties.name AS variety_name,
            locations.area,
            locations.row_name,
            locations.spot,
            locations.place_type
        FROM plants
        JOIN grape_varieties ON plants.variety_id = grape_varieties.id
        LEFT JOIN locations ON plants.location_id = locations.id
        ORDER BY plants.plant_code
        """
    )
    rows = cursor.fetchall()
    conn.close()
    return rows


def add_plant(
    plant_code,
    variety_id,
    clone_name,
    rootstock,
    planting_year,
    location_id,
    status,
    notes,
    purchase_place,
    purchase_date,
):
    """Insert a new plant into the database."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO plants
        (plant_code, variety_id, clone_name, rootstock, planting_year,
         location_id, status, notes, purchase_place, purchase_date)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            plant_code,
            variety_id,
            clone_name,
            rootstock,
            planting_year,
            location_id,
            status,
            notes,
            purchase_place,
            purchase_date,
        ),
    )
    conn.commit()
    conn.close()


def update_plant(
    plant_id,
    plant_code,
    variety_id,
    clone_name,
    rootstock,
    planting_year,
    location_id,
    status,
    notes,
    purchase_place,
    purchase_date,
):
    """Update an existing plant by its ID."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        UPDATE plants
        SET plant_code = ?,
            variety_id = ?,
            clone_name = ?,
            rootstock = ?,
            planting_year = ?,
            location_id = ?,
            status = ?,
            notes = ?,
            purchase_place = ?,
            purchase_date = ?
        WHERE id = ?
        """,
        (
            plant_code,
            variety_id,
            clone_name,
            rootstock,
            planting_year,
            location_id,
            status,
            notes,
            purchase_place,
            purchase_date,
            plant_id,
        ),
    )
    conn.commit()
    conn.close()


def delete_plant(plant_id):
    """Delete a plant by its ID."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM plants WHERE id = ?", (plant_id,))
    conn.commit()
    conn.close()


def format_location_label(location_row):
    """Create a human-readable label for a location."""
    place_type = location_row["place_type"] or "no type"
    return f"{location_row['area']} / {location_row['row_name']} / {location_row['spot']} ({place_type})"


varieties = get_varieties()
locations = get_locations()

if mode == "Saved plants":
    st.subheader("Saved plants")

    plants = get_plants()

    if plants:
        for plant in plants:
            with st.expander(f"{plant['plant_code']} - {plant['variety_name']}"):
                st.write(f"**Variety:** {plant['variety_name']}")
                st.write(f"**Clone:** {plant['clone_name'] or 'unknown'}")
                st.write(f"**Rootstock:** {plant['rootstock'] or ''}")
                st.write(f"**Planting year:** {plant['planting_year'] or ''}")
                st.write(f"**Purchase place:** {plant['purchase_place'] or ''}")
                st.write(f"**Purchase date:** {plant['purchase_date'] or ''}")

                if plant["location_id"]:
                    location_text = (
                        f"{plant['area']} / {plant['row_name']} / {plant['spot']}"
                        + (f" ({plant['place_type']})" if plant["place_type"] else "")
                    )
                else:
                    location_text = "Not selected"

                st.write(f"**Location:** {location_text}")
                st.write(f"**Status:** {plant['status'] or ''}")
                st.write(f"**Notes:** {plant['notes'] or ''}")
    else:
        st.info("No saved plants yet.")


elif mode == "Add plant":
    st.subheader("Add plant")

    if not varieties:
        st.warning("Add at least one variety first on the Varieties page.")
    elif not locations:
        st.warning("Add at least one location first on the Locations page.")
    else:
        variety_options = {row["name"]: row["id"] for row in varieties}
        location_options = {
            format_location_label(row): row["id"] for row in locations
        }

        status_options = ["Planted", "Planned", "Dead", "Moved"]

        with st.form("add_plant_form"):
            plant_code = st.text_input("Plant code")
            selected_variety = st.selectbox("Variety", list(variety_options.keys()))
            clone_name = st.text_input("Clone", value="unknown")
            rootstock = st.text_input("Rootstock")
            planting_year = st.number_input(
                "Planting year",
                min_value=1900,
                max_value=2100,
                value=2026,
            )
            purchase_place = st.text_input("Purchase place")
            purchase_date = st.date_input("Purchase date", value=date.today())
            selected_location = st.selectbox("Location", list(location_options.keys()))
            status = st.selectbox("Status", status_options)
            notes = st.text_area("Notes")

            submitted = st.form_submit_button("Save plant")

            if submitted:
                if not plant_code.strip():
                    st.error("Plant code is required.")
                else:
                    try:
                        add_plant(
                            plant_code=plant_code.strip(),
                            variety_id=variety_options[selected_variety],
                            clone_name=clone_name.strip() if clone_name.strip() else "unknown",
                            rootstock=rootstock.strip(),
                            planting_year=planting_year,
                            location_id=location_options[selected_location],
                            status=status,
                            notes=notes.strip(),
                            purchase_place=purchase_place.strip(),
                            purchase_date=str(purchase_date),
                        )
                        st.success(f"Plant '{plant_code}' saved successfully.")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error while saving plant: {e}")


elif mode == "Edit plant":
    st.subheader("Edit plant")

    plants = get_plants()

    if not plants:
        st.info("No plants available for editing.")
    elif not varieties:
        st.warning("Add at least one variety first on the Varieties page.")
    elif not locations:
        st.warning("Add at least one location first on the Locations page.")
    else:
        plant_options = {
            f"{plant['plant_code']} - {plant['variety_name']}": plant
            for plant in plants
        }

        selected_plant_label = st.selectbox(
            "Select plant",
            list(plant_options.keys()),
        )
        selected_plant = plant_options[selected_plant_label]

        variety_name_to_id = {row["name"]: row["id"] for row in varieties}
        variety_id_to_name = {row["id"]: row["name"] for row in varieties}
        variety_names = list(variety_name_to_id.keys())

        current_variety_name = variety_id_to_name[selected_plant["variety_id"]]
        current_variety_index = variety_names.index(current_variety_name)

        location_label_to_id = {
            format_location_label(row): row["id"] for row in locations
        }
        location_id_to_label = {value: key for key, value in location_label_to_id.items()}
        location_labels = list(location_label_to_id.keys())

        current_location_label = location_id_to_label.get(selected_plant["location_id"])
        current_location_index = (
            location_labels.index(current_location_label)
            if current_location_label in location_labels
            else 0
        )

        status_options = ["Planted", "Planned", "Dead", "Moved"]
        current_status_index = (
            status_options.index(selected_plant["status"])
            if selected_plant["status"] in status_options
            else 0
        )

        existing_purchase_date = selected_plant["purchase_date"]
        default_purchase_date = (
            date.fromisoformat(existing_purchase_date)
            if existing_purchase_date
            else date.today()
        )

        with st.form("edit_plant_form"):
            plant_code = st.text_input("Plant code", value=selected_plant["plant_code"] or "")
            selected_variety_name = st.selectbox(
                "Variety",
                variety_names,
                index=current_variety_index,
            )
            clone_name = st.text_input("Clone", value=selected_plant["clone_name"] or "unknown")
            rootstock = st.text_input("Rootstock", value=selected_plant["rootstock"] or "")
            planting_year = st.number_input(
                "Planting year",
                min_value=1900,
                max_value=2100,
                value=int(selected_plant["planting_year"]) if selected_plant["planting_year"] else 2026,
            )
            purchase_place = st.text_input(
                "Purchase place",
                value=selected_plant["purchase_place"] or "",
            )
            purchase_date = st.date_input("Purchase date", value=default_purchase_date)
            selected_location_label = st.selectbox(
                "Location",
                location_labels,
                index=current_location_index,
            )
            status = st.selectbox("Status", status_options, index=current_status_index)
            notes = st.text_area("Notes", value=selected_plant["notes"] or "")

            submitted = st.form_submit_button("Update plant")

            if submitted:
                if not plant_code.strip():
                    st.error("Plant code is required.")
                else:
                    try:
                        update_plant(
                            plant_id=selected_plant["id"],
                            plant_code=plant_code.strip(),
                            variety_id=variety_name_to_id[selected_variety_name],
                            clone_name=clone_name.strip() if clone_name.strip() else "unknown",
                            rootstock=rootstock.strip(),
                            planting_year=planting_year,
                            location_id=location_label_to_id[selected_location_label],
                            status=status,
                            notes=notes.strip(),
                            purchase_place=purchase_place.strip(),
                            purchase_date=str(purchase_date),
                        )
                        st.success("Plant updated successfully.")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error while updating plant: {e}")


elif mode == "Delete plant":
    st.subheader("Delete plant")

    plants = get_plants()

    if plants:
        plant_options = {
            f"{plant['plant_code']} - {plant['variety_name']}": plant
            for plant in plants
        }

        selected_plant_label = st.selectbox(
            "Select plant to delete",
            list(plant_options.keys()),
            key="delete_plant_select",
        )
        selected_plant = plant_options[selected_plant_label]

        confirm_delete = st.checkbox(
            "I confirm that I want to delete the selected plant",
            key="confirm_delete_plant",
        )

        if st.button("Delete plant", key="delete_plant_button"):
            if not confirm_delete:
                st.error("Please confirm deletion using the checkbox.")
            else:
                try:
                    delete_plant(selected_plant["id"])
                    st.success("Plant deleted successfully.")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error while deleting plant: {e}")
    else:
        st.info("No plants available for deletion.")