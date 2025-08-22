from flask import Flask, send_from_directory, jsonify
from flask_cors import CORS
import os
import sys

# Adicionar o diretório raiz do projeto Vercel (que é a pasta 'api') ao sys.path
# Isso permite que imports como 'models.user' funcionem
sys.path.insert(0, os.path.dirname(__file__))

try:
    # Agora os imports devem funcionar, pois 'api' está no sys.path
    from models.user import db
    from routes.user import user_bp
    from routes.proposal import proposal_bp
except ImportError as e:
    print(f"Erro de import: {e}")
    # Fallback para desenvolvimento local ou depuração
    db = None # Definir db como None para evitar NameError
    user_bp = None
    proposal_bp = None

app = Flask(__name__)
app.config["SECRET_KEY"] = "asdf#FGSgvasgf$5$WGT"

# Habilitar CORS para permitir requisições do frontend
CORS(app)

# Registrar blueprints se disponíveis
if user_bp and proposal_bp:
    app.register_blueprint(user_bp, url_prefix="/api")
    app.register_blueprint(proposal_bp, url_prefix="/api/proposal")
else:
    print("Blueprints não carregados - verifique os imports")

# Configuração do banco de dados
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///app.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

if db:
    try:
        db.init_app(app)
        with app.app_context():
            db.create_all()
    except Exception as e:
        print(f"Erro ao inicializar o banco de dados: {e}")
else:
    print("Banco de dados não configurado devido a erro de importação")

# Rota de teste para verificar se a API está funcionando
@app.route("/api/health")
def health_check():
    return jsonify({"status": "OK", "message": "API funcionando corretamente"})

# Servir arquivos estáticos do frontend
@app.route("/", defaults={"path": ""})
@app.route("/<path:path>")
def serve(path):
    static_folder = os.path.join(os.path.dirname(__file__), "..", "static")

    if path != "" and os.path.exists(os.path.join(static_folder, path)):
        return send_from_directory(static_folder, path)
    else:
        index_path = os.path.join(static_folder, "index.html")
        if os.path.exists(index_path):
            return send_from_directory(static_folder, "index.html")
        else:
            return jsonify({"error": "Frontend não encontrado", "path": static_folder}), 404

@app.route("/proposta/<proposal_id>")
def view_proposal_route(proposal_id):
    try:
        # Importar aqui para evitar problemas de dependência circular
        from routes.proposal import proposals_storage, view_proposal
        return view_proposal(proposal_id)
    except ImportError:
        return jsonify({"error": "Módulo de propostas não disponível"}), 500

# Para execução local
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)


