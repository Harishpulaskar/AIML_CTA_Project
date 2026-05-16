# Family Tree Knowledge System
# AI Mini Project

import networkx as nx
import matplotlib.pyplot as plt
import json
import os

# -------------------------------
# Knowledge Base
# -------------------------------

parent = {}

# -------------------------------
# Add Parent Relationship
# -------------------------------

def add_parent():

    p = input("Enter Parent Name: ").strip()
    c = input("Enter Child Name: ").strip()

    if p in parent:

        if c not in parent[p]:
            parent[p].append(c)

    else:
        parent[p] = [c]

    print(f"{p} is parent of {c}\n")


# -------------------------------
# Display Family Relationships
# -------------------------------

def display_family():

    print("\n--- FAMILY RELATIONSHIPS ---")

    if not parent:
        print("No data available.\n")
        return

    for p in parent:
        print(f"{p} -> {parent[p]}")

    print()


# -------------------------------
# Find Grandparent Relationship
# Rule:
# If Parent(X,Y) and Parent(Y,Z)
# Then Grandparent(X,Z)
# -------------------------------

def find_grandparent():

    found = False

    print("\n--- GRANDPARENT RELATIONSHIPS ---")

    for grandparent in parent:

        children = parent[grandparent]

        for child in children:

            if child in parent:

                grandchildren = parent[child]

                for grandchild in grandchildren:

                    print(f"{grandparent} is grandparent of {grandchild}")
                    found = True

    if not found:
        print("No grandparent relationship found.")

    print()


# -------------------------------
# Find Sibling Relationship
# Rule:
# If Parent(P,X) and Parent(P,Y)
# Then Sibling(X,Y)
# -------------------------------

def find_siblings():

    found = False

    print("\n--- SIBLING RELATIONSHIPS ---")

    for p in parent:

        children = parent[p]

        if len(children) > 1:

            for i in range(len(children)):
                for j in range(i + 1, len(children)):

                    print(f"{children[i]} and {children[j]} are siblings")
                    found = True

    if not found:
        print("No sibling relationship found.")

    print()


# -------------------------------
# Save Family Data
# -------------------------------

def save_data():

    filename = input("Enter file name to save (example: family.json): ")

    base_path = os.path.dirname(__file__)

    full_path = os.path.join(base_path, filename)

    with open(full_path, "w") as file:
        json.dump(parent, file, indent=4)

    print(f"\nFile saved at:\n{full_path}\n")


# -------------------------------
# Load Default Saved Data
# -------------------------------

def load_data():

    global parent

    try:

        with open("family_data.json", "r") as file:
            parent = json.load(file)

        print("Family data loaded successfully.\n")

    except FileNotFoundError:

        print("No saved data found.\n")


# -------------------------------
# Load External JSON File
# -------------------------------

def load_external_file():

    global parent

    filename = input("Enter JSON file name: ")

    try:

        with open(filename, "r") as file:
            parent = json.load(file)

        print(f"{filename} loaded successfully.\n")

    except FileNotFoundError:

        print("File not found.\n")

    except json.JSONDecodeError:

        print("Invalid JSON file.\n")


# -------------------------------
# Edit Family Tree
# -------------------------------

def edit_family_tree():

    print("\n--- EDIT FAMILY TREE ---")
    print("1. Delete Relationship")
    print("2. Delete Entire Person")

    choice = input("Enter your choice: ")

    # ---------------------------
    # Delete Relationship
    # ---------------------------

    if choice == '1':

        p = input("Enter Parent Name: ").strip()
        c = input("Enter Child Name to Remove: ").strip()

        if p in parent:

            if c in parent[p]:

                parent[p].remove(c)

                # Remove empty parent entry
                if len(parent[p]) == 0:
                    del parent[p]

                print(f"Relationship removed: {p} -> {c}\n")

            else:
                print("Child relationship not found.\n")

        else:
            print("Parent not found.\n")

    # ---------------------------
    # Delete Entire Person
    # ---------------------------

    elif choice == '2':

        person = input("Enter person name to delete completely: ").strip()

        # Remove as parent
        if person in parent:
            del parent[person]

        # Remove as child
        for p in list(parent.keys()):

            if person in parent[p]:

                parent[p].remove(person)

                # Remove empty parent entry
                if len(parent[p]) == 0:
                    del parent[p]

        print(f"{person} deleted completely from family tree.\n")

    else:
        print("Invalid choice.\n")


# -------------------------------
# Show Family Tree Graph
# -------------------------------

def show_family_graph():

    G = nx.DiGraph()

    # Add edges
    for p in parent:
        for c in parent[p]:
            G.add_edge(p, c)

    # Remove isolated nodes
    isolated_nodes = list(nx.isolates(G))
    G.remove_nodes_from(isolated_nodes)

    if len(G.nodes) == 0:
        print("No family data available.")
        return

    plt.figure(figsize=(12, 8))

    pos = {}

    # Find child nodes
    children_set = set()

    for p in parent:
        for c in parent[p]:
            children_set.add(c)

    # Find root nodes
    roots = [node for node in G.nodes if node not in children_set]

    visited = set()

    # Recursive hierarchy function
    def hierarchy_pos(node, x, y, dx):

        pos[node] = (x, y)
        visited.add(node)

        children = list(G.successors(node))

        if len(children) == 0:
            return

        start_x = x - dx * (len(children) - 1) / 2

        for i, child in enumerate(children):

            child_x = start_x + i * dx
            child_y = y - 2

            hierarchy_pos(child, child_x, child_y, dx / 1.5)

    # Position all roots
    for i, root in enumerate(roots):

        hierarchy_pos(root, i * 8, 0, 4)

    nx.draw(
        G,
        pos,
        with_labels=True,
        node_size=4000,
        node_color="lightblue",
        font_size=10,
        font_weight="bold",
        arrows=True
    )

    plt.title("Family Tree Knowledge Graph")

    plt.axis('off')

    plt.show()


# -------------------------------
# Main Menu
# -------------------------------

while True:

    print("\n====== FAMILY TREE KNOWLEDGE SYSTEM ======")
    print("1. Add Parent Relationship")
    print("2. Display Family Tree")
    print("3. Find Grandparent")
    print("4. Find Siblings")
    print("5. Show Family Tree Graph")
    print("6. Save Family Data")
    print("7. Load Default Saved Data")
    print("8. Load External JSON File")
    print("9. Edit Family Tree")
    print("10. Exit")

    choice = input("Enter your choice: ")

    if choice == '1':
        add_parent()

    elif choice == '2':
        display_family()

    elif choice == '3':
        find_grandparent()

    elif choice == '4':
        find_siblings()

    elif choice == '5':
        show_family_graph()

    elif choice == '6':
        save_data()

    elif choice == '7':
        load_data()

    elif choice == '8':
        load_external_file()

    elif choice == '9':
        edit_family_tree()

    elif choice == '10':
        print("Exiting Program...")
        break

    else:
        print("Invalid choice!\n")