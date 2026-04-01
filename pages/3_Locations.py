import sqlite3

import pandas as pd
import streamlit as st

from database import get_connection

st.title("Locations")

mode = st.radio(
    "Select action",
    [
        "View locations",
        "Add location",
        "Expand area",
        "Edit location",
        "Delete location",
    ],
    horizontal=True,
)


def normalize_area(area):
    """Normalize area names before saving them to the database."""
    return area.strip()


def normalize_row_name(row_name):
    """Normalize row labels to uppercase for consistent storage."""
    return row_name.strip().upper()


def location_exists(area, row_name, spot):
    """Return True if the given area / row / spot combination already exists."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT 1
        FROM locations
        WHERE area = ? AND row_name = ? AND spot = ?
        LIMIT 1
        """,
        (area, row_name, str(spot)),
    )
    result = cursor.fetchone()
    conn.close()
    return result is not None


def add_location(area, row_name, spot, place_type, notes):
    """Insert a single location into the database."""
    area = normalize_area(area)
    row_name = normalize_row_name(row_name)
    spot = str(int(spot))

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO locations (area, row_name, spot, place_type, notes)
        VALUES (?, ?, ?, ?, ?)
        """,
        (area, row_name, spot, place_type, notes),
    )
    conn.commit()
    conn.close()


def get_locations(area=None):
    """Fetch locations, optionally filtered by area."""
    conn = get_connection()
    cursor = conn.cursor()

    if area:
        cursor.execute(
            """
            SELECT *
            FROM locations
            WHERE area = ?
            ORDER BY row_name, CAST(spot AS INTEGER)
            """,
            (area,),
        )
    else:
        cursor.execute(
            """
            SELECT *
            FROM locations
            ORDER BY area, row_name, CAST(spot AS INTEGER)
            """
        )

    rows = cursor.fetchall()
    conn.close()
    return rows


def get_areas():
    """Fetch all distinct area names."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT DISTINCT area
        FROM locations
        ORDER BY area
        """
    )
    rows = cursor.fetchall()
    conn.close()
    return [row["area"] for row in rows]


def update_location(location_id, area, row_name, spot, place_type, notes):
    """Update an existing location by its ID."""
    area = normalize_area(area)
    row_name = normalize_row_name(row_name)
    spot = str(int(spot))

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        UPDATE locations
        SET area = ?, row_name = ?, spot = ?, place_type = ?, notes = ?
        WHERE id = ?
        """,
        (area, row_name, spot, place_type, notes, location_id),
    )
    conn.commit()
    conn.close()


def get_location_ids_for_area(area):
    """Return all location IDs belonging to the selected area."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT id
        FROM locations
        WHERE area = ?
        """,
        (area,),
    )
    rows = cursor.fetchall()
    conn.close()
    return [row["id"] for row in rows]


def get_rows_for_area(area):
    """Return all distinct row names for the selected area."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT DISTINCT row_name
        FROM locations
        WHERE area = ?
        ORDER BY row_name
        """,
        (area,),
    )
    rows = cursor.fetchall()
    conn.close()
    return [row["row_name"] for row in rows]


def get_location_ids_for_rows(area, row_names):
    """Return location IDs for selected rows inside the selected area."""
    if not row_names:
        return []

    conn = get_connection()
    cursor = conn.cursor()

    placeholders = ",".join(["?"] * len(row_names))
    query = f"""
        SELECT id
        FROM locations
        WHERE area = ?
          AND row_name IN ({placeholders})
    """
    cursor.execute(query, [area] + row_names)
    rows = cursor.fetchall()
    conn.close()
    return [row["id"] for row in rows]


def count_plants_for_location_ids(location_ids):
    """Count how many plants are linked to the given locations."""
    if not location_ids:
        return 0

    conn = get_connection()
    cursor = conn.cursor()

    placeholders = ",".join(["?"] * len(location_ids))
    query = f"""
        SELECT COUNT(*) AS plant_count
        FROM plants
        WHERE location_id IN ({placeholders})
    """
    cursor.execute(query, location_ids)
    result = cursor.fetchone()
    conn.close()
    return result["plant_count"] if result else 0


def delete_locations_by_ids(location_ids):
    """Delete one or more locations by their IDs."""
    if not location_ids:
        return 0

    conn = get_connection()
    cursor = conn.cursor()

    placeholders = ",".join(["?"] * len(location_ids))
    query = f"DELETE FROM locations WHERE id IN ({placeholders})"
    cursor.execute(query, location_ids)
    deleted_count = cursor.rowcount

    conn.commit()
    conn.close()
    return deleted_count


def add_bulk_locations(area, row_count, spots_per_row, place_type, notes):
    """Create a completely new area automatically with rows A, B, C..."""
    area = normalize_area(area)

    conn = get_connection()
    cursor = conn.cursor()
    created_count = 0

    for row_index in range(row_count):
        row_name = chr(65 + row_index)  # A, B, C...
        for spot_number in range(1, spots_per_row + 1):
            try:
                cursor.execute(
                    """
                    INSERT INTO locations (area, row_name, spot, place_type, notes)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (area, row_name, str(spot_number), place_type, notes),
                )
                created_count += 1
            except sqlite3.IntegrityError:
                # Ignore duplicates if some locations already exist.
                pass

    conn.commit()
    conn.close()
    return created_count


def get_max_spot_for_area(area):
    """Return the largest numeric spot value used inside the selected area."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT MAX(CAST(spot AS INTEGER)) AS max_spot
        FROM locations
        WHERE area = ?
        """,
        (area,),
    )
    result = cursor.fetchone()
    conn.close()
    return result["max_spot"] if result and result["max_spot"] is not None else 0


def get_place_type_for_area(area):
    """Use the first saved place type of an area as a default suggestion."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT place_type
        FROM locations
        WHERE area = ?
        ORDER BY id
        LIMIT 1
        """,
        (area,),
    )
    result = cursor.fetchone()
    conn.close()
    return result["place_type"] if result else ""


def add_rows_to_area(area, new_row_count, spots_per_row, place_type, notes):
    """Append new rows to the end of an existing area."""
    area = normalize_area(area)
    existing_rows = get_rows_for_area(area)

    conn = get_connection()
    cursor = conn.cursor()
    created_count = 0

    start_index = len(existing_rows)

    for i in range(new_row_count):
        row_name = chr(65 + start_index + i)
        for spot_number in range(1, spots_per_row + 1):
            try:
                cursor.execute(
                    """
                    INSERT INTO locations (area, row_name, spot, place_type, notes)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (area, row_name, str(spot_number), place_type, notes),
                )
                created_count += 1
            except sqlite3.IntegrityError:
                pass

    conn.commit()
    conn.close()
    return created_count


def extend_spots_in_area(area, new_max_spot, place_type, notes):
    """Extend all rows of an area to a new maximum spot count."""
    area = normalize_area(area)
    existing_rows = get_rows_for_area(area)
    current_max_spot = get_max_spot_for_area(area)

    if new_max_spot <= current_max_spot:
        return 0

    conn = get_connection()
    cursor = conn.cursor()
    created_count = 0

    for row_name in existing_rows:
        for spot_number in range(current_max_spot + 1, new_max_spot + 1):
            try:
                cursor.execute(
                    """
                    INSERT INTO locations (area, row_name, spot, place_type, notes)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (area, row_name, str(spot_number), place_type, notes),
                )
                created_count += 1
            except sqlite3.IntegrityError:
                pass

    conn.commit()
    conn.close()
    return created_count


def get_plants_for_area(area):
    """Fetch all plants linked to locations inside the selected area."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT
            plants.id,
            plants.plant_code,
            plants.location_id,
            grape_varieties.name AS variety_name
        FROM plants
        JOIN grape_varieties ON plants.variety_id = grape_varieties.id
        JOIN locations ON plants.location_id = locations.id
        WHERE locations.area = ?
        ORDER BY plants.plant_code
        """,
        (area,),
    )
    rows = cursor.fetchall()
    conn.close()
    return rows


def get_variety_short_name(variety_name):
    """Create a compact grid label for a variety name."""
    if not variety_name:
        return "???"

    words = variety_name.strip().split()

    if len(words) == 1:
        return words[0][:3].upper()

    return "".join(word[:1].upper() for word in words[:3])


def build_location_grid(locations, plants):
    """Build a dataframe representing an area grid with locations and plants."""
    if not locations:
        return pd.DataFrame()

    row_names = sorted({str(loc["row_name"]).strip().upper() for loc in locations})

    spot_numbers = []
    for loc in locations:
        spot = str(loc["spot"]).strip()
        if spot.isdigit():
            spot_numbers.append(int(spot))

    if not spot_numbers:
        return pd.DataFrame()

    max_spot = max(spot_numbers)

    plants_by_location_id = {}
    for plant in plants:
        plants_by_location_id[plant["location_id"]] = plant

    locations_by_key = {}
    for loc in locations:
        key = (
            str(loc["row_name"]).strip().upper(),
            str(loc["spot"]).strip(),
        )
        locations_by_key[key] = loc

    grid_data = []
    for row_name in row_names:
        row_data = {"Row": f"Row {row_name}"}

        for spot in range(1, max_spot + 1):
            matching_location = locations_by_key.get((row_name, str(spot)))

            if matching_location:
                plant = plants_by_location_id.get(matching_location["id"])

                if plant:
                    short_name = get_variety_short_name(plant["variety_name"])
                    row_data[str(spot)] = f"🌱 {short_name}"
                else:
                    place_type = matching_location["place_type"] or ""
                    short_map = {
                        "open field": "O",
                        "tunnel": "T",
                        "greenhouse": "G",
                        "other": "X",
                    }
                    row_data[str(spot)] = short_map.get(place_type.lower(), "✓") if place_type else "✓"
            else:
                row_data[str(spot)] = ""

        grid_data.append(row_data)

    return pd.DataFrame(grid_data)


def style_grid(df):
    """Apply simple visual styling for the location grid."""
    def color_cell(value):
        if isinstance(value, str) and value.startswith("🌱"):
            return "background-color: #dcedc8"
        if value == "O":
            return "background-color: #e8f5e9"
        if value == "T":
            return "background-color: #e3f2fd"
        if value == "G":
            return "background-color: #fff8e1"
        if value == "X":
            return "background-color: #eeeeee"
        return ""

    styled = df.style

    for col in df.columns:
        if col != "Row":
            styled = styled.map(color_cell, subset=[col])

    styled = styled.set_properties(
        subset=["Row"],
        **{
            "background-color": "#f5f5f5",
            "color": "#333333",
        },
    )

    return styled


place_type_options = ["open field", "tunnel", "greenhouse", "other"]


if mode == "Add location":
    with st.form("add_location_form"):
        st.subheader("Add a single location")

        area = st.text_input("Area", placeholder="Example: Area 1 or Greenhouse 2")
        row_name = st.text_input("Row", placeholder="Example: A")
        spot = st.number_input("Spot", min_value=1, max_value=1000, value=1, step=1)
        place_type = st.selectbox("Place type", place_type_options)
        notes = st.text_area("Notes")

        submitted = st.form_submit_button("Save location")

        if submitted:
            area = normalize_area(area)
            row_name = normalize_row_name(row_name)

            if not area:
                st.error("Area is required.")
            elif not row_name:
                st.error("Row is required.")
            elif len(row_name) > 3:
                st.error("Row name is too long.")
            elif location_exists(area, row_name, spot):
                st.error("This location already exists.")
            else:
                try:
                    add_location(area, row_name, spot, place_type, notes)
                    st.success("Location saved successfully.")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error while saving location: {e}")

    with st.form("bulk_add_locations_form"):
        st.subheader("Create a new area automatically")

        bulk_area = st.text_input("Area name", placeholder="Example: Area 1 or Greenhouse 2")
        row_count = st.number_input("Number of rows", min_value=1, max_value=26, value=5, step=1)
        spots_per_row = st.number_input("Spots per row", min_value=1, max_value=500, value=15, step=1)
        bulk_place_type = st.selectbox("Place type", place_type_options, key="bulk_place_type")
        bulk_notes = st.text_area("Shared notes", key="bulk_notes")

        bulk_submitted = st.form_submit_button("Create area")

        if bulk_submitted:
            bulk_area = normalize_area(bulk_area)

            if not bulk_area:
                st.error("Area name is required.")
            else:
                try:
                    created_count = add_bulk_locations(
                        bulk_area,
                        int(row_count),
                        int(spots_per_row),
                        bulk_place_type,
                        bulk_notes,
                    )
                    st.success(f"{created_count} locations created.")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error while creating area: {e}")


elif mode == "Expand area":
    areas = get_areas()

    st.subheader("Expand an existing area")

    if areas:
        with st.form("expand_area_rows_form"):
            selected_area_for_rows = st.selectbox("Select area", areas, key="expand_rows_area")
            additional_rows = st.number_input(
                "Number of new rows to add",
                min_value=1,
                max_value=26,
                value=1,
                step=1,
            )
            row_spots = st.number_input(
                "Spots per new row",
                min_value=1,
                max_value=500,
                value=max(get_max_spot_for_area(selected_area_for_rows), 1),
                step=1,
            )

            row_place_type_default = get_place_type_for_area(selected_area_for_rows) or "open field"
            row_place_type = st.selectbox(
                "Place type for new rows",
                place_type_options,
                index=place_type_options.index(row_place_type_default)
                if row_place_type_default in place_type_options
                else 0,
                key="row_place_type",
            )
            row_notes = st.text_area("Notes for new rows", key="row_notes")

            submit_add_rows = st.form_submit_button("Add new rows to the end of the area")

            if submit_add_rows:
                try:
                    created_count = add_rows_to_area(
                        selected_area_for_rows,
                        int(additional_rows),
                        int(row_spots),
                        row_place_type,
                        row_notes,
                    )
                    st.success(f"{created_count} new locations created for the added rows.")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error while adding rows: {e}")

        with st.form("expand_area_spots_form"):
            selected_area_for_spots = st.selectbox("Select area", areas, key="expand_spots_area")
            current_max_spot = get_max_spot_for_area(selected_area_for_spots)
            new_max_spot = st.number_input(
                f"New maximum number of spots per row (current: {current_max_spot})",
                min_value=max(current_max_spot, 1),
                max_value=1000,
                value=max(current_max_spot, 1),
                step=1,
            )

            spot_place_type_default = get_place_type_for_area(selected_area_for_spots) or "open field"
            spot_place_type = st.selectbox(
                "Place type for new spots",
                place_type_options,
                index=place_type_options.index(spot_place_type_default)
                if spot_place_type_default in place_type_options
                else 0,
                key="spot_place_type",
            )
            spot_notes = st.text_area("Notes for new spots", key="spot_notes")

            submit_extend_spots = st.form_submit_button("Extend the number of spots in existing rows")

            if submit_extend_spots:
                if int(new_max_spot) <= current_max_spot:
                    st.error("The new maximum spot count must be greater than the current one.")
                else:
                    try:
                        created_count = extend_spots_in_area(
                            selected_area_for_spots,
                            int(new_max_spot),
                            spot_place_type,
                            spot_notes,
                        )
                        st.success(f"{created_count} new locations created for the selected area.")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error while extending spots: {e}")
    else:
        st.info("No saved areas available for expansion yet.")


elif mode == "View locations":
    st.subheader("Saved locations")

    areas = get_areas()

    if areas:
        selected_area = st.selectbox("Select area", areas, index=0)

        st.markdown(f"### 📍 {selected_area}")

        locations = get_locations(selected_area)

        if locations:
            plants = get_plants_for_area(selected_area)
            grid_df = build_location_grid(locations, plants)
            st.dataframe(style_grid(grid_df), use_container_width=True, hide_index=True)

            st.caption("O = open field, T = tunnel, G = greenhouse, X = other, 🌱 = plant")

            varieties = {}
            for plant in plants:
                short = get_variety_short_name(plant["variety_name"])
                varieties[short] = plant["variety_name"]

            if varieties:
                st.markdown("### 🌱 Varieties in this area")

                cols = st.columns(3)
                for i, (short, full_name) in enumerate(sorted(varieties.items())):
                    cols[i % 3].write(f"**{short}** = {full_name}")
        else:
            st.info("No locations found in the selected area.")
    else:
        st.info("No saved areas yet.")


elif mode == "Edit location":
    st.subheader("Edit location")

    areas = get_areas()

    if areas:
        selected_area_for_edit = st.selectbox("Select area", areas, key="edit_area")
        locations = get_locations(selected_area_for_edit)

        if locations:
            location_options = {
                f"{loc['area']} / {loc['row_name']} / {loc['spot']}": loc
                for loc in locations
            }

            selected_label = st.selectbox(
                "Select location",
                list(location_options.keys()),
            )
            selected_location = location_options[selected_label]

            current_place_type = selected_location["place_type"] or "open field"
            current_place_type_index = (
                place_type_options.index(current_place_type)
                if current_place_type in place_type_options
                else 0
            )

            with st.form("edit_location_form"):
                area = st.text_input(
                    "Area",
                    value=selected_location["area"] or "",
                    placeholder="Example: Area 1 or Greenhouse 2",
                )
                row_name = st.text_input("Row", value=selected_location["row_name"] or "")
                spot = st.number_input(
                    "Spot",
                    min_value=1,
                    max_value=1000,
                    value=int(selected_location["spot"]) if str(selected_location["spot"]).isdigit() else 1,
                    step=1,
                )
                place_type = st.selectbox("Place type", place_type_options, index=current_place_type_index)
                notes = st.text_area("Notes", value=selected_location["notes"] or "")

                submitted = st.form_submit_button("Update location")

                if submitted:
                    area = normalize_area(area)
                    row_name = normalize_row_name(row_name)

                    if not area:
                        st.error("Area is required.")
                    elif not row_name:
                        st.error("Row is required.")
                    elif len(row_name) > 3:
                        st.error("Row name is too long.")
                    else:
                        try:
                            duplicate = location_exists(area, row_name, spot)
                            same_values = (
                                area == selected_location["area"]
                                and row_name == selected_location["row_name"]
                                and str(int(spot)) == str(selected_location["spot"])
                            )

                            if duplicate and not same_values:
                                st.error("A location with this area / row / spot combination already exists.")
                            else:
                                update_location(
                                    selected_location["id"],
                                    area,
                                    row_name,
                                    spot,
                                    place_type,
                                    notes,
                                )
                                st.success("Location updated successfully.")
                                st.rerun()
                        except Exception as e:
                            st.error(f"Error while updating location: {e}")
        else:
            st.info("No locations found in the selected area.")
    else:
        st.info("No locations available for editing.")


elif mode == "Delete location":
    st.subheader("Delete locations")

    areas = get_areas()

    if areas:
        delete_mode = st.radio(
            "Delete mode",
            [
                "Selected locations",
                "Selected rows",
                "Whole area",
            ],
            key="delete_mode",
        )

        if delete_mode == "Selected locations":
            selected_area_for_delete = st.selectbox(
                "Select area",
                areas,
                key="delete_locations_area",
            )

            area_locations = get_locations(selected_area_for_delete)

            location_options = {
                f"{loc['area']} / {loc['row_name']} / {loc['spot']}": loc["id"]
                for loc in area_locations
            }

            selected_location_labels = st.multiselect(
                "Select locations to delete",
                list(location_options.keys()),
                key="delete_locations_multiselect",
            )

            selected_location_ids = [location_options[label] for label in selected_location_labels]

            location_count = len(selected_location_ids)
            plant_count = count_plants_for_location_ids(selected_location_ids)

            st.write(f"Locations selected for deletion: **{location_count}**")
            st.write(f"Linked plants: **{plant_count}**")

            confirm_delete = st.checkbox(
                "I understand that deleting the selected locations cannot be undone",
                key="confirm_delete_locations",
            )

            if st.button("Delete selected locations", key="delete_selected_locations_button"):
                if not selected_location_ids:
                    st.error("Select at least one location.")
                elif not confirm_delete:
                    st.error("Please confirm deletion using the checkbox.")
                elif plant_count > 0:
                    st.error("Deletion blocked: some selected locations are linked to plants.")
                else:
                    try:
                        deleted_count = delete_locations_by_ids(selected_location_ids)
                        st.success(f"{deleted_count} locations deleted successfully.")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error while deleting locations: {e}")

        elif delete_mode == "Selected rows":
            selected_area_for_row_delete = st.selectbox(
                "Select area",
                areas,
                key="delete_rows_area",
            )

            area_rows = get_rows_for_area(selected_area_for_row_delete)

            selected_rows = st.multiselect(
                "Select rows to delete",
                area_rows,
                key="delete_rows_multiselect",
            )

            selected_location_ids = get_location_ids_for_rows(
                selected_area_for_row_delete,
                selected_rows,
            )

            location_count = len(selected_location_ids)
            plant_count = count_plants_for_location_ids(selected_location_ids)

            st.write(f"Locations selected through rows: **{location_count}**")
            st.write(f"Linked plants: **{plant_count}**")

            confirm_delete = st.checkbox(
                "I understand that deleting the selected rows cannot be undone",
                key="confirm_delete_rows",
            )

            if st.button("Delete selected rows", key="delete_selected_rows_button"):
                if not selected_rows:
                    st.error("Select at least one row.")
                elif not confirm_delete:
                    st.error("Please confirm deletion using the checkbox.")
                elif plant_count > 0:
                    st.error("Deletion blocked: selected rows contain linked plants.")
                else:
                    try:
                        deleted_count = delete_locations_by_ids(selected_location_ids)
                        st.success(f"{deleted_count} locations deleted from the selected rows.")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error while deleting rows: {e}")

        elif delete_mode == "Whole area":
            selected_area_for_full_delete = st.selectbox(
                "Select area to delete",
                areas,
                key="delete_full_area",
            )

            selected_location_ids = get_location_ids_for_area(selected_area_for_full_delete)

            location_count = len(selected_location_ids)
            plant_count = count_plants_for_location_ids(selected_location_ids)

            st.write(f"Locations selected from area: **{location_count}**")
            st.write(f"Linked plants: **{plant_count}**")

            confirm_delete = st.checkbox(
                f"I understand that deleting the whole area '{selected_area_for_full_delete}' cannot be undone",
                key="confirm_delete_area",
            )

            if st.button("Delete whole area", key="delete_full_area_button"):
                if not selected_location_ids:
                    st.error("No deletable locations found in the selected area.")
                elif not confirm_delete:
                    st.error("Please confirm deletion using the checkbox.")
                elif plant_count > 0:
                    st.error("Deletion blocked: the selected area contains linked plants.")
                else:
                    try:
                        deleted_count = delete_locations_by_ids(selected_location_ids)
                        st.success(
                            f"{deleted_count} locations deleted from area '{selected_area_for_full_delete}'."
                        )
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error while deleting area: {e}")
    else:
        st.info("No areas available for deletion.")