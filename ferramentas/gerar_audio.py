# Gera os efeitos sonoros e a narração do passeio guiado pela API de som/voz da ElevenLabs.
# Uso:  py -3.13 -I ferramentas/gerar_audio.py [--so sons|voz] [--refazer nome1,nome2]
# Chave: variável ELEVEN_CHAVE ou o arquivo apontado por ELEVEN_CHAVE_ARQ (nunca é impressa).
import json, os, sys, time, urllib.request, urllib.error

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SONS = os.path.join(RAIZ, "sons")
API = "https://api.elevenlabs.io"
VOZ_NARRADOR = "tOvnjdEbmOvl7OegWlJN"  # narrador do jogo de rally (voz desenhada; id público, sem chave)

def chave():
    k = os.environ.get("ELEVEN_CHAVE", "").strip()
    arq = os.environ.get("ELEVEN_CHAVE_ARQ", "")
    if not k and arq and os.path.exists(arq):
        k = open(arq, encoding="utf-8").read().strip()
    if not k:
        sys.exit("sem chave: defina ELEVEN_CHAVE ou ELEVEN_CHAVE_ARQ")
    return k

EFEITOS = {  # nome: (prompt, duração em s, laço)
    "motor_loop": ("Steady seamless loop of a large diesel sugarcane harvester engine working under load, low rumble with hydraulic pump whine, outdoors", 8.0, True),
    "processamento_loop": ("Seamless loop of sugarcane stalks being fed between heavy rollers and chopped by fast rotating chopper drums inside a harvester: steady rhythmic crunching and chopping, juicy cracking of cane, metal conveyor chain clatter, industrial fan whoosh, no engine", 8.0, True),
    "modo_trabalhar": ("Heavy diesel engine starting and revving up, hydraulic pumps engaging, outdoors", 3.0, False),
    "modo_explodir": ("Mechanical parts separating in sequence, metallic clunks, bolts popping and a pneumatic hiss with a soft whoosh", 2.2, False),
    "modo_raiox": ("Futuristic scanner sweep, soft electronic hum with a rising tone and a light shimmer", 2.0, False),
    "clique": ("Short crisp clear button click for a game menu, close and dry", 0.5, False),
    "acerto": ("Cheerful short success chime, two bright rising notes, kids learning game", 1.0, False),
    "erro": ("Gentle low friendly error bonk, short, kids learning game", 0.8, False),
    "medalha": ("Short triumphant fanfare with sparkles, reward jingle for a kids learning game", 2.5, False),
    "comp_despontador": ("Rotating cutting disc slicing leafy sugarcane tops, whirring blade and leaves swishing", 2.0, False),
    "comp_divisores": ("Large rotating spiral auger brushing through tall sugarcane stalks, rustling leaves and a hydraulic motor", 2.5, False),
    "comp_facas_laterais": ("Serrated rotating disc cutting tangled leaves and stalks, quick slicing whirr", 1.8, False),
    "comp_rolo_tombador": ("Heavy finned roller pushing sugarcane stalks forward, creaking stalks and rustling leaves", 2.0, False),
    "comp_corte_base": ("Two spinning steel cutting discs chopping thick sugarcane stalks at ground level, crunching and soil spraying", 2.2, False),
    "comp_rolo_levantador": ("Finned metal roller lifting cut cane stalks, rhythmic heavy thumps", 1.8, False),
    "comp_rolos_alimentadores": ("Rows of heavy metal rollers pulling sugarcane stalks through a feed chute, rhythmic rumbling and squeaks", 2.5, False),
    "comp_picador": ("Fast rotating chopper drums chopping sugarcane stalks into short pieces, rapid rhythmic chopping", 2.2, False),
    "comp_extrator_primario": ("Large industrial fan blowing hard, strong whoosh of air carrying dry leaves", 2.2, False),
    "comp_elevador": ("Metal chain conveyor with slats carrying chopped cane upward, clanking chain and tumbling pieces", 2.5, False),
    "comp_extrator_secundario": ("Medium industrial fan spinning up with an airy whoosh", 2.0, False),
    "comp_cabine": ("Heavy machine cab door closing, then soft dashboard beeps and an air conditioning hum", 2.2, False),
    "comp_motor": ("Large six cylinder diesel engine revving, deep rumble", 2.5, False),
    "comp_tanques": ("Diesel fuel being pumped into a large tank, liquid gurgling and a pump hum", 2.2, False),
    "comp_esteiras": ("Steel crawler tracks of a heavy machine rolling over soil, clanking track links", 2.5, False),
    "comp_chassi": ("Loud heavy hammer strike on a thick steel beam, clear metallic clang with a deep ringing resonance", 1.8, False),
    "comp_acesso": ("Work boots climbing metal ladder steps, metallic footsteps and a handrail grab", 2.0, False),
}

def falas():
    # mesmo texto dos cartões do passeio (index.html, PASSOS), para legenda e voz baterem
    return json.load(open(os.path.join(RAIZ, "data", "falas_passeio.json"), encoding="utf-8"))

def post(caminho, corpo, k):
    req = urllib.request.Request(API + caminho, data=json.dumps(corpo).encode(), method="POST",
                                 headers={"xi-api-key": k, "Content-Type": "application/json", "Accept": "audio/mpeg"})
    with urllib.request.urlopen(req, timeout=180) as r:
        return r.read()

def gravar(nome, dados):
    os.makedirs(SONS, exist_ok=True)
    p = os.path.join(SONS, nome + ".mp3")
    open(p, "wb").write(dados)
    print(f"ok {nome}.mp3 {len(dados)//1024} KB")

def main():
    args = sys.argv[1:]
    so = args[args.index("--so") + 1] if "--so" in args else ""
    refazer = set(args[args.index("--refazer") + 1].split(",")) if "--refazer" in args else set()
    k = chave()
    if so in ("", "sons"):
        for nome, (txt, dur, laco) in EFEITOS.items():
            if os.path.exists(os.path.join(SONS, nome + ".mp3")) and nome not in refazer:
                continue
            corpo = {"text": txt, "duration_seconds": dur, "prompt_influence": 0.5}
            if laco:
                corpo["loop"] = True
            try:
                gravar(nome, post("/v1/sound-generation?output_format=mp3_44100_128", corpo, k))
            except urllib.error.HTTPError as e:
                if laco and e.code in (400, 422):
                    corpo.pop("loop")
                    gravar(nome, post("/v1/sound-generation?output_format=mp3_44100_128", corpo, k))
                else:
                    print(f"falhou {nome}: HTTP {e.code} {e.read()[:200]!r}")
            time.sleep(0.4)
    if so in ("", "voz"):
        for i, txt in enumerate(falas(), 1):
            nome = f"onb_{i:02d}"
            if os.path.exists(os.path.join(SONS, nome + ".mp3")) and nome not in refazer:
                continue
            corpo = {"text": txt, "model_id": "eleven_v3", "language_code": "pt",
                     "voice_settings": {"stability": 0.5, "similarity_boost": 0.75}}
            try:
                gravar(nome, post(f"/v1/text-to-speech/{VOZ_NARRADOR}?output_format=mp3_44100_128", corpo, k))
            except urllib.error.HTTPError as e:
                print(f"falhou {nome}: HTTP {e.code} {e.read()[:200]!r}")

if __name__ == "__main__":
    main()
