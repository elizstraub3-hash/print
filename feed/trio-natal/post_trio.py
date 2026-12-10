"""Publica o trio de Natal no feed (pedido explícito da Eliz, 10/12/2026). Ordem 3 -> 2 -> 1."""
import json, subprocess, time, sys
B = 'https://graph.facebook.com/v21.0'; IG = '17841460199986069'
SHA = sys.argv[1]
RAW = f'https://raw.githubusercontent.com/elizstraub3-hash/print/{SHA}/feed/trio-natal/'
CAP = """Ainda dá tempo de garantir a joia perfeita para impressionar quem você ama 🎄💍

Alianças, solitários e joias em ouro 18k, feitas por ourives com mais de 20 anos de experiência e com garantia vitalícia.
✨ 10x sem juros ou 10% de desconto no PIX

🎓 E já temos novidades em joias de formatura! Pergunta pra gente.

📲 Chama no WhatsApp (41) 99944-1433 ou agende sua visita pelo link na bio.

#shimmerjoias #ouro18k #presentedenatal #natal #aliancas #solitario #aneldenoivado #pedidodecasamento #joiasdeformatura #formatura #curitiba"""
def post(path, data):
    r = subprocess.run(['curl', '-sS', '-X', 'POST', f'{B}/{path}'] + sum([['--data-urlencode', f'{k}={v}'] for k, v in data.items()], []), capture_output=True, text=True)
    return json.loads(r.stdout)
def get(path): return json.loads(subprocess.run(['curl', '-sS', f'{B}/{path}'], capture_output=True, text=True).stdout)
for n in (3, 2, 1):
    c = post(f'{IG}/media', {'image_url': RAW + f'trio-natal-{n}.jpg', 'caption': CAP}); print(n, c)
    for _ in range(30):
        s = get(f"{c['id']}?fields=status_code"); 
        if s.get('status_code') == 'FINISHED': break
        time.sleep(3)
    p = post(f'{IG}/media_publish', {'creation_id': c['id']}); print('publicado', n, p)
    print(get(f"{p['id']}?fields=permalink"))
    time.sleep(20)
