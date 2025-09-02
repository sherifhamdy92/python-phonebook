from flask import Flask, render_template, request, redirect, url_for
import csv
import os

app = Flask(__name__)
CSV_FILE = "phonebook.csv"

def load_phonebook():
    phonebook = {}
    if os.path.exists(CSV_FILE):
        with open(CSV_FILE, mode='r') as file:
            reader = csv.DictReader(file)
            for row in reader:
                phonebook[row["number"]] = row["name"]
    return phonebook

def save_phonebook(phonebook):
    with open(CSV_FILE, mode='w', newline='') as file:
        writer = csv.writer(file)
        writer.writerow(["number", "name"])
        for number, name in phonebook.items():
            writer.writerow([number, name])

def save_new_entry(number, name):
    with open(CSV_FILE, mode='a', newline='') as file:
        writer = csv.writer(file)
        writer.writerow([number, name])

@app.route("/", methods=["GET", "POST"])
def index():
    message = ""
    phonebook = load_phonebook()

    if request.method == "POST":
        action = request.form.get("action")

        if action == "search":
            query = request.form.get("query")
            if query.isdigit():
                name = phonebook.get(query)
                message = f"Name: {name}" if name else "Number not found"
            else:
                result = [num for num, n in phonebook.items() if n.lower() == query.lower()]
                message = f"Number(s): {', '.join(result)}" if result else "Name not found"

        elif action == "add":
            name = request.form.get("name").capitalize()
            number = request.form.get("number")
            if not number.isdigit() or len(number) != 10:
                message = "Invalid number"
            elif number in phonebook:
                message = "Number already exists"
            else:
                save_new_entry(number, name)
                message = "Entry added successfully!"

    phonebook = load_phonebook()
    return render_template("index.html", phonebook=phonebook, message=message)

@app.route("/edit/<number>", methods=["GET", "POST"])
def edit_entry(number):
    phonebook = load_phonebook()
    if number not in phonebook:
        return redirect(url_for("index"))

    if request.method == "POST":
        new_name = request.form.get("name").capitalize()
        new_number = request.form.get("number")
        if not new_number.isdigit() or len(new_number) != 10:
            return render_template("edit.html", number=number, name=phonebook[number], message="Invalid number")
        #Update data
        del phonebook[number]
        phonebook[new_number] = new_name
        save_phonebook(phonebook)
        return redirect(url_for("index"))

    return render_template("edit.html", number=number, name=phonebook[number])

@app.route("/delete/<number>")
def delete_entry(number):
    phonebook = load_phonebook()
    if number in phonebook:
        del phonebook[number]
        save_phonebook(phonebook)
    return redirect(url_for("index"))

if __name__ == "__main__":
    app.run(debug=True)
