from flask import render_template, request, redirect, url_for, flash, session
from app import app
from app.utils import ler_pontos, ler_comentarios, escrever_comentario, editar_comentario, excluir_comentario
from app.recomendacao import recomendar_pontos

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/historia")
def historia():
    return render_template("historia.html")


@app.route("/pontos-turisticos")
def turistico():
    pontos_lista = ler_pontos()
    return render_template("pontos.html", pontos=pontos_lista)


@app.route("/pontos-turisticos/<int:ponto_id>")
def ponto_detalhe(ponto_id):
    pontos = ler_pontos()

    ponto = None
    for p in pontos:
        if int(p['id']) == ponto_id:
            ponto = p
            break

    if ponto is None:
        return render_template("404.html"), 404

    # Busca e filtra os comentários específicos deste ponto turístico
    todos_comentarios = ler_comentarios()
    comentarios_filtrados = [c for c in todos_comentarios if int(c['ponto_id']) == ponto_id]

    return render_template("card_base.html", ponto=ponto, comentarios=comentarios_filtrados)


@app.route("/pontos-turisticos/<int:ponto_id>/comentar", methods=["POST"])
def comentar(ponto_id):
    autor = session.get("usuario")
    
    if not autor:
        flash("Você precisa estar logado para comentar.", "erro")
        return redirect(url_for('auth.login'))
    
    texto = request.form.get('texto')

    if texto:
        escrever_comentario(ponto_id, autor, texto)
        flash('Comentario adicionado com sucesso!', 'success')

    else:
        flash('Por favor, escreva um comentario.', 'warning')
    
    return redirect(url_for('ponto_detalhe', ponto_id=ponto_id))

@app.route("/pontos-turisticos/<int:ponto_id>/comentario/<int:comentario_id>/editar", methods=["POST"])
def editar_comentario_rota(ponto_id, comentario_id):
    # busca o nome do usuario logado na sessao
    usuario_logado = session.get('usuario')

    # se nao houver usuario logado, barra a ação
    if not usuario_logado:
        flash('Voce precisa estar logado para editar comenários.', 'erro')
        return redirect(url_for('auth.login'))
    
    # carrega todos os comentarios do arquivo
    comentarios = ler_comentarios()
    comentario = None

    # percorre a lista buscando o comentario com o id passado pela URL
    for c in comentarios:
        if int(c['id']) == comentario_id:
            comentario = c
            break
    
    # validacao: se o comentarioo nao existir ou se o autor nao for o usuario logado
    if comentario is None or comentario['autor'] != usuario_logado:
        flash('Você não tem permissão para editar este comentário.', 'erro')
        return redirect(url_for('ponto_detalhe', ponto_id = ponto_id))
    
    # se passou na validação, recebe o novo texto digitado no formulario
    novo_texto = request.form.get('texto')

    # verifica se o novo texto nao esta em branco
    if novo_texto:
        # chama a funcao de edicao, passando o id e o novo texto
        editar_comentario(comentario_id, novo_texto)
        flash('Comentario atualizado com sucesso!', 'success')
    else:
        # avisa que nao pode estar em branco
        flash('O comentário não pode ficar vazio.', 'warning')

    return redirect(url_for('ponto_detalhe', ponto_id=ponto_id))

@app.route("/pontos-turisticos/<int:ponto_id>/comentarios/<int:comentario_id>/excluir", methods=["POST"])
def excluir_comentario_rota(ponto_id, comentario_id):
    # carrega todos os comentarios
    comentarios = ler_comentarios()

    comentario_alvo = None
    # percorre a lista pra encontrar o comentario correspondente
    for c in comentarios:
        if int(c['id']) == comentario_id:
            comentario_alvo = c
            break
    
    # se o id passado na url nao corresponder a nenhum comentario
    if comentario_alvo is None:
        flash('Comentário não encontrado.', 'erro')
        return redirect(url_for('ponto_detalhe', ponto_id=ponto_id))
    
    # validacao: verifica sem quem esta logado é DIFERENTE de quem esta tentando editar
    if session.get('usuario') != comentario_alvo['autor']:
        flash('Você não tem permissão para excluir este comentário.', 'erro')
        return redirect(url_for('ponto_detalhe', ponto_id=ponto_id))
    
    # passou da verificação: o usuario é o dono do comentario
    # chama a funcao de exclusao passando o id do comentario alvo
    excluir_comentario(comentario_id)

    flash('Comentário excluído com sucesso.', 'sucesso')
    # recarrega a pagina de detalhes do ponto
    return redirect(url_for('ponto_detalhe', ponto_id=ponto_id))

@app.route('/meus-destinos', methods= ['GET', 'POST'])
def destinos():
    pontos = []

    #so processa quando o usuario envia o formulario
    if request.method == 'POST':

        # coleta as respostas onde cada campo vira uma lista
        objetivo   = request.form.getlist('objetivo')
        companhia  = request.form.getlist('companhia')
        periodo    = request.form.getlist('periodo')
        orcamento  = request.form.getlist('orcamento')

        # chama o recomendacao.py e recebe a lista com 5 pontos
        pontos = recomendar_pontos(objetivo, companhia, periodo, orcamento)
 
        # Converte categoria pra lista pro template funcionar
        # template espera lista, mas no csv a categoria esta como uma string simples
        for ponto in pontos:
            ponto['categoria'] = [ponto['categoria']]

    # ao acessar pela primeira vez, o metodo é get: retorna o formulario sem pontos
    # ao responder, o metodo é post e entao retorna a pagina com os pontos
    return render_template('meus_destinos.html', pontos=pontos)
