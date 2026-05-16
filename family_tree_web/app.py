from flask import Flask, render_template, request, redirect
import networkx as nx
import matplotlib.pyplot as plt
import json

# ============================================
# Flask App
# ============================================

app = Flask(__name__)

# ============================================
# Knowledge Base
# ============================================

people = {}

# ============================================
# Home Page
# ============================================

@app.route('/')
def home():
    return render_template(
        'index.html',
        people=people,
        result=None
    )

# ============================================
# Add Person
# ============================================

@app.route('/add_person', methods=['POST'])
def add_person():

    name = request.form['name'].strip()
    gender = request.form['gender'].strip()

    if name not in people:

        people[name] = {
            "gender": gender,
            "parents": [],
            "children": [],
            "spouse": None
        }

    return redirect('/')

# ============================================
# Add Parent Child Relationship
# ============================================

@app.route('/add_parent_child', methods=['POST'])
def add_parent_child():

    parent1 = request.form['parent1'].strip()
    parent2 = request.form['parent2'].strip()
    child = request.form['child'].strip()

    # Validation
    if parent1 not in people or parent2 not in people or child not in people:

        return """
        <script>
        alert('All persons must exist before creating relationship.');
        window.location.href='/';
        </script>
        """

    # Parent 1
    if child not in people[parent1]['children']:
        people[parent1]['children'].append(child)

    if parent1 not in people[child]['parents']:
        people[child]['parents'].append(parent1)

    # Parent 2
    if child not in people[parent2]['children']:
        people[parent2]['children'].append(child)

    if parent2 not in people[child]['parents']:
        people[child]['parents'].append(parent2)

    return redirect('/')

# ============================================
# Add Husband Wife Relationship
# ============================================

@app.route('/add_spouse', methods=['POST'])
def add_spouse():

    person1 = request.form['person1'].strip()
    person2 = request.form['person2'].strip()

    if person1 not in people or person2 not in people:

        return """
        <script>
        alert('Both persons must exist before marriage relation.');
        window.location.href='/';
        </script>
        """

    people[person1]['spouse'] = person2
    people[person2]['spouse'] = person1

    return redirect('/')

# ============================================
# Search Family Relationships
# ============================================

@app.route('/search_relationship', methods=['POST'])
def search_relationship():

    name = request.form['search_name'].strip()

    if name not in people:

        return render_template(
            'index.html',
            people=people,
            result=f"{name} does not exist in family data."
        )

    # ========================================
    # Parents
    # ========================================

    parents = people[name]['parents']

    if len(parents) == 0:
        parents_text = "No parents found"
    else:
        parents_text = ", ".join(parents)

    # ========================================
    # Siblings
    # ========================================

    siblings = set()

    for parent in parents:

        for child in people[parent]['children']:

            if child != name:
                siblings.add(child)

    if len(siblings) == 0:
        siblings_text = "No siblings found"
    else:
        siblings_text = ", ".join(siblings)

    # ========================================
    # Grandparents
    # ========================================

    grandparents = set()

    for parent in parents:

        for gp in people[parent]['parents']:
            grandparents.add(gp)

    if len(grandparents) == 0:
        grandparents_text = "No grandparents found"
    else:
        grandparents_text = ", ".join(grandparents)

    # ========================================
    # Final Result
    # ========================================

    result = f"""
    Person: {name}

    Parents:
    {parents_text}

    Siblings:
    {siblings_text}

    Grandparents:
    {grandparents_text}
    """

    return render_template(
        'index.html',
        people=people,
        result=result
    )

# ============================================
# Display Family Table
# ============================================

@app.route('/table')
def table():
    return render_template('table.html', people=people)

# ============================================
# Save Data
# ============================================

@app.route('/save')
def save_data():

    with open('family_data.json', 'w') as file:
        json.dump(people, file, indent=4)

    return redirect('/')

# ============================================
# Load Data
# ============================================

@app.route('/load')
def load_data():

    global people

    try:

        with open('family_data.json', 'r') as file:
            people = json.load(file)

    except:
        pass

    return redirect('/')

# ============================================
# Family Tree Graph using Matplotlib
# ============================================

@app.route('/graph')
def graph():

    G = nx.DiGraph()

    pos = {}

    plt.figure(figsize=(14, 8))

    level_gap = -3
    sibling_gap = 4

    visited = set()

    spouse_edges = []

    # ========================================
    # Find Root Nodes
    # ========================================

    children_set = set()

    for person in people:

        for child in people[person]['children']:
            children_set.add(child)

    roots = [p for p in people if p not in children_set]

    current_root_x = 0

    # ========================================
    # Recursive Tree Layout
    # ========================================

    def build_tree(person, x, y):

        if person in visited:
            return

        visited.add(person)

        G.add_node(person)

        pos[person] = (x, y)

        # ====================================
        # Husband-Wife Relation
        # ====================================

        spouse = people[person]['spouse']

        if spouse:

            spouse_x = x + 2
            spouse_y = y

            if spouse not in pos:

                G.add_node(spouse)

                pos[spouse] = (spouse_x, spouse_y)

            spouse_edges.append((person, spouse))

        # ====================================
        # Children
        # ====================================

        children = people[person]['children']

        if len(children) == 0:
            return

        start_x = x - ((len(children)-1) * sibling_gap)/2

        for i, child in enumerate(children):

            child_x = start_x + i * sibling_gap
            child_y = y + level_gap

            G.add_node(child)

            pos[child] = (child_x, child_y)

            G.add_edge(person, child)

            build_tree(child, child_x, child_y)

    # ========================================
    # Build Trees
    # ========================================

    for root in roots:

        build_tree(root, current_root_x, 0)

        current_root_x += 12

    # ========================================
    # Draw Parent-Child Graph
    # ========================================

    nx.draw(
        G,
        pos,
        with_labels=True,
        node_size=6000,
        node_color='lightblue',
        font_size=10,
        font_weight='bold',
        arrows=True
    )

    # ========================================
    # Draw Husband-Wife Red Lines
    # ========================================

    for edge in spouse_edges:

        x1, y1 = pos[edge[0]]
        x2, y2 = pos[edge[1]]

        plt.plot(
            [x1, x2],
            [y1, y2],
            color='red',
            linewidth=3
        )

    plt.title("AI Family Tree")

    plt.axis('off')

    plt.savefig('static/family_tree.png')

    plt.close()

    return redirect('/static/family_tree.png')

# ============================================
# Run Flask App
# ============================================

if __name__ == '__main__':
    app.run(debug=True)