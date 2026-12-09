import random

from flask import Flask, redirect, render_template, request
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

# O banco fica no arquivo instance/trunfo.db
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///trunfo.db"
db = SQLAlchemy(app)

class Card(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    img = db.Column(db.String(100), nullable=False)
    raridade = db.Column(db.String(20), nullable=False)
    viralidade = db.Column(db.Integer, nullable=False)
    zoeira = db.Column(db.Integer, nullable=False)
    nostalgia = db.Column(db.Integer, nullable=False)

    # A carta sabe calcular o próprio poder
    def poder_total(self):
        return self.viralidade + self.zoeira + self.nostalgia

    # Procura a fonte da imagem nas cartas iniciais
    def fonte(self):
        for carta in cartas.values():
            if carta["img"] == self.img:
                return carta["fonte"]
        return ""

    def __repr__(self):
        return f"<Card {self.id}: {self.nome}>"

# As cartas iniciais: só entram no banco na primeira vez
cartas = {
    "serjao" : {
                    "nome" : "Serjão Berranteiro",
                    "img" : "serjao berranteiro.jpeg",
                    "fonte" : "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTbeQzHqdtgtMsXvss-CDQRMcGMcfGHDS_MP9k2xPXbJtxB39pnGPhTBYA&s=10",
                    "raridade" : "lendaria",
                    "viralidade" : 95,
                    "zoeira" : 85,
                    "nostalgia" : 60
                },
    "alegria" : {
                    "nome" : "Para nossa alegria",
                    "img" : "para nossa alegria.png",
                    "fonte" : "https://www.myinstants.com/pt/instant/para-nossa-alegria/",
                    "raridade" : "comum",
                    "viralidade" : 80,
                    "zoeira" : 70,
                    "nostalgia" : 90
                },
         
}

with app.app_context():
    db.create_all()
    if Card.query.count() == 0:
        for carta in cartas.values():
            nova = Card(
                nome=carta["nome"],
                img=carta["img"],
                raridade=carta["raridade"],
                viralidade=carta["viralidade"],
                zoeira=carta["zoeira"],
                nostalgia=carta["nostalgia"]
            )
            db.session.add(nova)
        db.session.commit()



@app.route("/")
def index():
    # Filtro da coleção: /?raridade=rara mostra só as raras
    filtro = request.args.get("raridade", "todas")
    cards = Card.query.order_by(Card.id).all()
    return render_template("index.html", cards=cards, filtro=filtro)


@app.route("/regras")
def regras():
    return render_template("regras.html")


# Mostra uma carta pelo id
@app.route("/carta/<int:id>")
def carta(id):
    card = db.session.get(Card, id)
    if card is None:                 # id não existe? volta para a coleção
        return redirect("/")
    return render_template("carta.html", card=card)


# Pacotinho: sorteia uma carta e vai direto para o duelo
@app.route("/pacotinho")
def pacotinho():
    card = random.choice(Card.query.all())
    return redirect(f"/duelo/{card.id}")


# Duelo, passo 1: escolher o atributo
@app.route("/duelo/<int:id>")
def escolher_atributo(id):
    minha = db.session.get(Card, id)
    if minha is None:                # id não existe? volta para a coleção
        return redirect("/")
    return render_template("atributo.html", minha=minha)


# Duelo, passo 2: comparar com uma carta sorteada
@app.route("/duelo/<int:id>/<atributo>")
def resultado(id, atributo):
    minha = db.session.get(Card, id)
    if minha is None:
        return redirect("/")
    if atributo not in ["viralidade", "zoeira", "nostalgia"]:
        return redirect(f"/duelo/{id}")   # atributo errado? volta para a escolha

    outras = Card.query.filter(Card.id != id).all()
    if len(outras) == 0:             # só tem uma carta? duela com ela mesma
        outras = [minha]
    adversaria = random.choice(outras)

    meu_valor = getattr(minha, atributo)
    valor_adversaria = getattr(adversaria, atributo)

    if meu_valor > valor_adversaria:
        resultado = "Você venceu!"
    elif meu_valor < valor_adversaria:
        resultado = "Você perdeu!"
    else:
        resultado = "Empate!"

    return render_template("resultado.html",
                           atributo=atributo,
                           minha=minha,
                           adversaria=adversaria,
                           meu_valor=meu_valor,
                           valor_adversaria=valor_adversaria,
                           resultado=resultado,
                           poder_total=minha.poder_total())


# Rota para criar carta
@app.route("/criar")
def criar():
    cards = Card.query.order_by(Card.id).all()
    return render_template("criar.html", cards=cards)


# Guarda a carta nova no banco de dados
@app.route("/carta_criada", methods=["POST"])
def carta_criada():
    card = Card(nome=request.form["nome"],
                img=request.form["imagem"],
                raridade=request.form["raridade"],
                viralidade=int(request.form["viralidade"]),
                zoeira=int(request.form["zoeira"]),
                nostalgia=int(request.form["nostalgia"]))
    db.session.add(card)
    db.session.commit()
    return redirect(f"/carta/{card.id}")


if __name__ == "__main__":
    app.run(debug=True)