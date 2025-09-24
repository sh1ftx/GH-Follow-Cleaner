import requests
import time

# === CONFIGURAÇÃO ===
GITHUB_TOKEN = "GITHUB_TOKEN_HERE"

HEADERS = {
    "Authorization": f"Bearer {GITHUB_TOKEN}",
    "Accept": "application/vnd.github+json"
}

def fetch_all(url):
    """Faz requisições paginadas para a API do GitHub e retorna uma lista de logins."""
    users = []
    page = 1
    while True:
        resp = requests.get(url, headers=HEADERS, params={"per_page": 100, "page": page})
        if resp.status_code != 200:
            raise RuntimeError(f"Erro ao buscar {url}: {resp.status_code} - {resp.text}")
        data = resp.json()
        if not data:
            break
        users.extend([u["login"] for u in data])
        page += 1
    return set(users)

def get_following():
    return fetch_all("https://api.github.com/user/following")

def get_followers():
    return fetch_all("https://api.github.com/user/followers")

def unfollow_user(username):
    """Envia requisição DELETE para deixar de seguir um usuário."""
    url = f"https://api.github.com/user/following/{username}"
    resp = requests.delete(url, headers=HEADERS)
    if resp.status_code == 204:
        print(f"Deixou de seguir: {username}")
    else:
        print(f"Falha ao deixar de seguir {username}: {resp.status_code} - {resp.text}")

def mass_unfollow(user_list, delay=0.5):
    """Deixa de seguir todos os usuários da lista, com delay para não saturar a API."""
    for user in sorted(user_list):
        unfollow_user(user)
        time.sleep(delay)

if __name__ == "__main__":
    print("Buscando lista de seguidores e seguidos...")
    following = get_following()
    followers = get_followers()

    nao_me_seguem = following - followers

    if not nao_me_seguem:
        print("Você segue apenas pessoas que também te seguem! Nada para fazer.")
    else:
        print(f"🔎 Encontrados {len(nao_me_seguem)} usuários que você segue e não te seguem de volta:\n")
        for user in sorted(nao_me_seguem):
            print(f"- {user}")

        confirm = input("\n Deseja deixar de seguir TODOS eles? (s/n): ").strip().lower()
        if confirm == "s":
            print("\n Iniciando unfollow em massa...")
            mass_unfollow(nao_me_seguem)
            print("\n Processo concluído!")
        else:
            print("\n Nenhuma ação realizada.")

