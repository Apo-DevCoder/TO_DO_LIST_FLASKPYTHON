import json
from flask import Flask, render_template, request, redirect, url_for, session

app = Flask(__name__)
app.secret_key = 'your_secret_key'

with open('data.json', 'r', encoding='utf-8') as file:
    task_list = json.load(file)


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

    task = request.form['task']
    categorie = request.form['categorie']
    creator = session['user']

    item = {'creator': creator, 'task': task, 'categorie': categorie}
    task_list.append(item)

    with open('data.json', 'w', encoding='utf-8' ) as file:
        json.dump(task_list, file, ensure_ascii=False, indent=4)
   
    return redirect(url_for('index'))



if __name__ == '__main__':
    app.run(debug=True, host="0.0.0.0")




