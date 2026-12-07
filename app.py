import json, uuid, os
from flask import Flask, render_template, request, redirect, url_for, session
from werkzeug.middleware.proxy_fix import ProxyFix
from notifier import mark_modified
from dotenv import load_dotenv
from tools import *

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv('SKEY')
app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1)


@app.route('/', methods=['GET', 'POST'])
def index():

    if 'family' not in session:
        return redirect(url_for('login'))
    else :

        family = session['family']
        user = session['user']

        house_tasks = []
        to_buy_tasks = []
        other_tasks = []

    try:
        with open(f'./json/{session["family"]}.json', 'r', encoding='utf-8') as file:
            task_list = json.load(file)

            for task in task_list:
                if task['categorie'] == 'maison':
                    house_tasks.append(task)
                elif task['categorie'] == 'courses':
                    to_buy_tasks.append(task)
                else:
                    other_tasks.append(task)

        if 'success' in request.args:
            success = request.args.get('success')
            return render_template('index.html', family=family, user=user, house_tasks=house_tasks, to_buy_tasks=to_buy_tasks, other_tasks=other_tasks, success=success)
        else:
            return render_template('index.html', family=family, user=user, house_tasks=house_tasks, to_buy_tasks=to_buy_tasks, other_tasks=other_tasks)
    except:
        return redirect(url_for('login'))
    

@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':
        family = request.form['family'].upper()
        username = request.form['username']
        password = hash_password(request.form['password'])

        with open('./json/users.json', 'r', encoding='utf-8') as file:
            users = json.load(file)
            users_list = users

        user_entry = next((user for user in users_list if user['family'] == family), None)

        if user_entry is None or user_entry['password'] != password:
            return render_template('login.html', error='nom de famille ou mot de passe incorrect.')
        else:
            session['family'] = family
            session['user'] = username

            return redirect(url_for('index'))
        
    else:
        success = request.args.get('success')
        return render_template('login.html', success=success)


@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':
        family = request.form['family'].upper()
        password = request.form['password']
        confirm_password = request.form['confirm_password']

        with open('./json/users.json', 'r', encoding='utf-8') as file:
            users = json.load(file)
            users_list = users

            if any(user['family'] == family for user in users_list):
                return render_template('register.html', error='Ce nom de famille est déjà utilisé.')
            else:
                if password == confirm_password:
                    hashed_password = hash_password(password)
                    new_user = {'family': family, 'password': hashed_password}
                    users_list.append(new_user)

                    with open('./json/users.json', 'w', encoding='utf-8') as file:
                        json.dump(users_list, file, ensure_ascii=False, indent=4)

                    with open(f'./json/{family}.json', 'w', encoding='utf-8') as file:
                        json.dump([], file, ensure_ascii=False, indent=4)

                    with open(f'./json/{family}_email.json', 'w', encoding='utf-8') as file:
                                json.dump([], file, ensure_ascii=False, indent=4)

                    redirect_url = url_for('login', success='Enregistrement réussi.')
                    return redirect(redirect_url)
                else:
                    return render_template('register.html', error='Les mots de passe ne correspondent pas.')
    else:
        return render_template('register.html')


@app.route('/add_email', methods=['GET', 'POST'])
def add_email():
    if 'family' not in session:
        return redirect(url_for('login'))

    if 'error' in request.args:
        error = request.args.get('error')
        return render_template('add_email.html', error=error)

    if request.method == 'POST':
        email = request.form['email']
 
        with open(f'./json/{session["family"]}_email.json', 'r', encoding='utf-8') as file:
            emails_list = json.load(file)

            if email not in emails_list:
                emails_list.append(email)

                with open(f'./json/{session["family"]}_email.json', 'w', encoding='utf-8') as file:
                    json.dump(emails_list, file, ensure_ascii=False, indent=4)

                    success = 'Adresse email ajoutée avec succès.'
                    return redirect(url_for('index', success=success))

            else:
                error = 'Cette adresse email est déjà utilisée. Veuillez en choisir une autre.'
                return redirect(url_for('add_email', error=error))

    else:
        return render_template('add_email.html')


@app.route('/add_task', methods=['POST'])
def add_task():

    if 'family' not in session:
        return redirect(url_for('login'))

    num_id = str(uuid.uuid4())
    task = request.form['task']
    categorie = request.form['categorie']
    creator = session['user']

    with open(f'./json/{session["family"]}.json', 'r', encoding='utf-8') as file:
        tasks = json.load(file)
        task_list = tasks

    item = {'num_id': num_id, 'creator': creator, 'task': task, 'categorie': categorie, 'done': False}
    task_list.append(item)

    with open(f'./json/{session["family"]}.json', 'w', encoding='utf-8' ) as file:
        json.dump(task_list, file, ensure_ascii=False, indent=4)

    mark_modified(session['family'])
   
    return redirect(url_for('index'))


@app.route('/toggle_task/<task_id>')
def toggle_task(task_id):
    if 'user' not in session:
        return redirect(url_for('login'))

    with open(f'./json/{session["family"]}.json', 'r', encoding='utf-8') as file:
        tasks = json.load(file)

    for task in tasks:
        if task.get('num_id') == task_id:
            task['done'] = not task.get('done', False)
            break

    with open(f'./json/{session["family"]}.json', 'w', encoding='utf-8') as file:
        json.dump(tasks, file, ensure_ascii=False, indent=4)

    return redirect(url_for('index'))


@app.route('/delete_task/<task_id>')
def delete_task(task_id):

    if 'user' not in session:
        return redirect(url_for('login'))

    with open(f'./json/{session["family"]}.json', 'r', encoding='utf-8') as file:
        tasks = json.load(file)

    tasks = [task for task in tasks if task.get('num_id') != task_id]

    with open(f'./json/{session["family"]}.json', 'w', encoding='utf-8') as file:
        json.dump(tasks, file, ensure_ascii=False, indent=4)

    return redirect(url_for('index'))


@app.route('/delete_all/<task_cat>')
def delete_all(task_cat):

    if 'user' not in session:
        return redirect(url_for('login'))

    with open(f'./json/{session["family"]}.json', 'r', encoding='utf-8') as file:
        tasks = json.load(file)

    tasks = [task for task in tasks if task.get('categorie') != task_cat]

    with open(f'./json/{session["family"]}.json', 'w', encoding='utf-8') as file:
        json.dump(tasks, file, ensure_ascii=False, indent=4)

    return redirect(url_for('index'))

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))


if __name__ == '__main__':
    app.run(debug=True, host="0.0.0.0")




