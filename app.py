import json, uuid
from flask import Flask, render_template, request, redirect, url_for, session

app = Flask(__name__)
app.secret_key = 'your_secret_key'


@app.route('/', methods=['GET', 'POST'])
def index():

    if 'user' not in session:
        return redirect(url_for('login'))
    else :
        user = session['user']

        house_tasks = []
        to_buy_tasks = []
        other_tasks = []

        with open('data.json', 'r', encoding='utf-8') as file:
            task_list = json.load(file)

            for task in task_list:
                if task['categorie'] == 'maison':
                    house_tasks.append(task)
                elif task['categorie'] == 'courses':
                    to_buy_tasks.append(task)
                else:
                    other_tasks.append(task)

        return render_template('index.html', user=user, house_tasks=house_tasks, to_buy_tasks=to_buy_tasks, other_tasks=other_tasks)


@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':
        username = request.form['username']
        session['user'] = username
        return redirect(url_for('index'))
    else:
        return render_template('login.html')


@app.route('/add_task', methods=['POST'])
def add_task():

    if 'user' not in session:
        return redirect(url_for('login'))

    num_id = str(uuid.uuid4())
    task = request.form['task']
    categorie = request.form['categorie']
    creator = session['user']

    with open('data.json', 'r', encoding='utf-8') as file:
        tasks = json.load(file)
        task_list = tasks

    item = {'num_id': num_id, 'creator': creator, 'task': task, 'categorie': categorie, 'done': False}
    task_list.append(item)

    with open('data.json', 'w', encoding='utf-8' ) as file:
        json.dump(task_list, file, ensure_ascii=False, indent=4)
   
    return redirect(url_for('index'))


@app.route('/toggle_task/<task_id>')
def toggle_task(task_id):
    if 'user' not in session:
        return redirect(url_for('login'))

    with open('data.json', 'r', encoding='utf-8') as file:
        tasks = json.load(file)

    for task in tasks:
        if task.get('num_id') == task_id:
            task['done'] = not task.get('done', False)
            break

    with open('data.json', 'w', encoding='utf-8') as file:
        json.dump(tasks, file, ensure_ascii=False, indent=4)

    return redirect(url_for('index'))


@app.route('/delete_task/<task_id>')
def delete_task(task_id):

    if 'user' not in session:
        return redirect(url_for('login'))

    with open('data.json', 'r', encoding='utf-8') as file:
        tasks = json.load(file)

    tasks = [task for task in tasks if task.get('num_id') != task_id]

    with open('data.json', 'w', encoding='utf-8') as file:
        json.dump(tasks, file, ensure_ascii=False, indent=4)

    return redirect(url_for('index'))


@app.route('/delete_all/<task_cat>')
def delete_all(task_cat):

    if 'user' not in session:
        return redirect(url_for('login'))

    with open('data.json', 'r', encoding='utf-8') as file:
        tasks = json.load(file)

    tasks = [task for task in tasks if task.get('categorie') != task_cat]

    with open('data.json', 'w', encoding='utf-8') as file:
        json.dump(tasks, file, ensure_ascii=False, indent=4)

    return redirect(url_for('index'))



if __name__ == '__main__':
    app.run(debug=True, host="0.0.0.0")




