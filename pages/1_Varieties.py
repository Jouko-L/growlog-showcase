import streamlit as st
from database import get_connection

st.title("Varieties")

mode = st.radio(
    "Select action",
    [
        "Saved varieties",
        "Add variety",
        "Edit variety",
        "Delete variety",
    ],
    horizontal=True,
)


def add_variety(
    name,
    color,
    use_type,
    frost_resistance,
    ripening_time,
    disease_resistance,
    growth_strength,
    notes,
):
    """Insert a new grape variety into the database."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO grape_varieties
        (name, color, use_type, frost_resistance, ripening_time,
         disease_resistance, growth_strength, notes)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            name,
            color,
            use_type,
            frost_resistance,
            ripening_time,
            disease_resistance,
            growth_strength,
            notes,
        ),
    )
    conn.commit()
    conn.close()


def get_varieties():
    """Fetch all grape varieties ordered alphabetically by name."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM grape_varieties ORDER BY name")
    rows = cursor.fetchall()
    conn.close()
    return rows


def update_variety(
    variety_id,
    name,
    color,
    use_type,
    frost_resistance,
    ripening_time,
    disease_resistance,
    growth_strength,
    notes,
):
    """Update an existing grape variety by its ID."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        UPDATE grape_varieties
        SET name = ?, color = ?, use_type = ?, frost_resistance = ?,
            ripening_time = ?, disease_resistance = ?, growth_strength = ?, notes = ?
        WHERE id = ?
        """,
        (
            name,
            color,
            use_type,
            frost_resistance,
            ripening_time,
            disease_resistance,
            growth_strength,
            notes,
            variety_id,
        ),
    )
    conn.commit()
    conn.close()


def variety_has_plants(variety_id):
    """Return True if the selected variety is linked to one or more plants."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM plants WHERE variety_id = ?", (variety_id,))
    count = cursor.fetchone()[0]
    conn.close()
    return count > 0


def delete_variety(variety_id):
    """Delete a grape variety by its ID."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM grape_varieties WHERE id = ?", (variety_id,))
    conn.commit()
    conn.close()


if mode == "Saved varieties":
    st.subheader("Saved varieties")

    varieties = get_varieties()

    if varieties:
        for variety in varieties:
            with st.expander(variety["name"]):
                st.write(f"**Color:** {variety['color'] or ''}")
                st.write(f"**Use type:** {variety['use_type'] or ''}")
                st.write(f"**Frost resistance:** {variety['frost_resistance'] or ''}")
                st.write(f"**Ripening time:** {variety['ripening_time'] or ''}")
                st.write(f"**Disease resistance:** {variety['disease_resistance'] or ''}")
                st.write(f"**Growth strength:** {variety['growth_strength'] or ''}")
                st.write(f"**Notes:** {variety['notes'] or ''}")
    else:
        st.info("No saved varieties yet.")


elif mode == "Add variety":
    st.subheader("Add variety")

    # These option lists make the public showcase look more structured
    # than using free-text fields for everything.
    color_options = ["", "Blue", "Red", "Green", "White", "Rosé", "Other"]
    use_type_options = ["", "Fresh eating", "Wine", "Juice", "Multi-purpose", "Other"]
    frost_options = ["", "Low", "Medium", "High", "Very high"]
    ripening_options = ["", "Early", "Mid-season", "Late"]
    disease_options = ["", "Low", "Medium", "High"]
    growth_options = ["", "Weak", "Moderate", "Strong", "Very strong"]

    with st.form("add_variety_form"):
        name = st.text_input("Variety name")
        color = st.selectbox("Color", color_options)
        use_type = st.selectbox("Use type", use_type_options)
        frost_resistance = st.selectbox("Frost resistance", frost_options)
        ripening_time = st.selectbox("Ripening time", ripening_options)
        disease_resistance = st.selectbox("Disease resistance", disease_options)
        growth_strength = st.selectbox("Growth strength", growth_options)
        notes = st.text_area("Notes")

        submitted = st.form_submit_button("Save variety")

        if submitted:
            if not name.strip():
                st.error("Variety name is required.")
            else:
                try:
                    add_variety(
                        name.strip(),
                        color.strip(),
                        use_type.strip(),
                        frost_resistance.strip(),
                        ripening_time.strip(),
                        disease_resistance.strip(),
                        growth_strength.strip(),
                        notes.strip(),
                    )
                    st.success(f"Variety '{name}' saved successfully.")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error while saving variety: {e}")


elif mode == "Edit variety":
    st.subheader("Edit variety")

    varieties = get_varieties()

    if varieties:
        variety_dict = {v["name"]: v for v in varieties}

        selected_name = st.selectbox("Select variety", list(variety_dict.keys()))
        selected_variety = variety_dict[selected_name]

        color_options = ["", "Blue", "Red", "Green", "White", "Rosé", "Other"]
        use_type_options = ["", "Fresh eating", "Wine", "Juice", "Multi-purpose", "Other"]
        frost_options = ["", "Low", "Medium", "High", "Very high"]
        ripening_options = ["", "Early", "Mid-season", "Late"]
        disease_options = ["", "Low", "Medium", "High"]
        growth_options = ["", "Weak", "Moderate", "Strong", "Very strong"]

        with st.form("edit_variety_form"):
            name = st.text_input("Variety name", value=selected_variety["name"] or "")
            color = st.selectbox(
                "Color",
                color_options,
                index=color_options.index(selected_variety["color"])
                if selected_variety["color"] in color_options
                else 0,
            )
            use_type = st.selectbox(
                "Use type",
                use_type_options,
                index=use_type_options.index(selected_variety["use_type"])
                if selected_variety["use_type"] in use_type_options
                else 0,
            )
            frost_resistance = st.selectbox(
                "Frost resistance",
                frost_options,
                index=frost_options.index(selected_variety["frost_resistance"])
                if selected_variety["frost_resistance"] in frost_options
                else 0,
            )
            ripening_time = st.selectbox(
                "Ripening time",
                ripening_options,
                index=ripening_options.index(selected_variety["ripening_time"])
                if selected_variety["ripening_time"] in ripening_options
                else 0,
            )
            disease_resistance = st.selectbox(
                "Disease resistance",
                disease_options,
                index=disease_options.index(selected_variety["disease_resistance"])
                if selected_variety["disease_resistance"] in disease_options
                else 0,
            )
            growth_strength = st.selectbox(
                "Growth strength",
                growth_options,
                index=growth_options.index(selected_variety["growth_strength"])
                if selected_variety["growth_strength"] in growth_options
                else 0,
            )
            notes = st.text_area("Notes", value=selected_variety["notes"] or "")

            submitted = st.form_submit_button("Update variety")

            if submitted:
                if not name.strip():
                    st.error("Variety name is required.")
                else:
                    try:
                        update_variety(
                            selected_variety["id"],
                            name.strip(),
                            color.strip(),
                            use_type.strip(),
                            frost_resistance.strip(),
                            ripening_time.strip(),
                            disease_resistance.strip(),
                            growth_strength.strip(),
                            notes.strip(),
                        )
                        st.success("Variety updated successfully.")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error while updating variety: {e}")
    else:
        st.info("No varieties available for editing.")


elif mode == "Delete variety":
    st.subheader("Delete variety")

    varieties = get_varieties()

    if varieties:
        variety_options = {v["name"]: v for v in varieties}
        selected_name = st.selectbox(
            "Select variety to delete",
            list(variety_options.keys()),
            key="delete_variety_select",
        )
        selected_variety = variety_options[selected_name]

        confirm_delete = st.checkbox(
            "I confirm that I want to delete the selected variety",
            key="confirm_delete_variety",
        )

        if st.button("Delete variety", key="delete_variety_button"):
            if not confirm_delete:
                st.error("Please confirm deletion using the checkbox.")
            elif variety_has_plants(selected_variety["id"]):
                st.error("This variety cannot be deleted because it is linked to existing plants.")
            else:
                try:
                    delete_variety(selected_variety["id"])
                    st.success("Variety deleted successfully.")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error while deleting variety: {e}")
    else:
        st.info("No varieties available for deletion.")