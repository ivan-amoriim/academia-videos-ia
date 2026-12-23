"""ia11 refeito do zero no estilo de animação de "Up - Altas Aventuras" (pedido do usuário, 06/12).
Gera os lotes do ChatGPT em duas etapas (as imagens antigas ficam em imagens/; as novas vão para imagens_up/):
    python projetos/<nome>/ferramentas/estilo_imagens.py
    python chatgpt/chatgpt.py lote projetos/<nome>/seedance/lote-up-e1.json   (retratos, cenários, objetos)
    python chatgpt/chatgpt.py lote projetos/<nome>/seedance/lote-up-e2.json   (fichas de 3 painéis + camisa com suor; usam os retratos)
    python projetos/<nome>/ferramentas/estilo_imagens.py --revisao                -> projetos/<nome>/seedance/revisao_up_*.jpg
"""
import json, sys
from pathlib import Path

SEED = Path(__file__).resolve().parent.parent / "seedance"
OUT = "imagens_up"

UP = ("ART STYLE (most important): a frame from a 3D animated feature film in the art style of Pixar's \"Up\" (2009). "
      "Strongly CARICATURED, graphic shape language: every character is designed from one or two bold simple shapes "
      "(square, rectangle, circle, triangle) with pushed proportions: big expressive heads, chunky hands, small or stubby "
      "bodies where the design asks for it, big noses and ears allowed; simple clean silhouettes readable in black. "
      "Smooth simplified stylised surfaces with a soft painterly finish (no pores, no realistic skin, no plastic shine), "
      "slightly matte clay-like skin, hair as simple sculpted shapes, simple fabric folds. Warm storybook colour palette, "
      "saturated but soft, cinematic soft key light with a warm rim light. NOT realistic proportions, NOT photorealistic, "
      "NOT generic AI 3D, NOT anime, NOT 2D.")
UP_LUGAR = ("ART STYLE (most important): a background from a 3D animated feature film in the art style of Pixar's \"Up\" "
            "(2009): stylised, slightly exaggerated and simplified shapes (chunky rounded furniture, playful proportions, a "
            "little crooked and handmade), soft painterly textures, a warm storybook palette, soft cinematic light with "
            "colour in the shadows, gentle atmosphere. Readable, uncluttered, like a set designed for animation, not a "
            "photo. NOT photorealistic, NOT generic AI 3D, NOT 2D.")
FIM_RET = ("CHARACTER DESIGN PORTRAIT: chest-up, face LARGE, three-quarter view towards the camera, an expression full of "
           "personality, plain warm light-grey seamless background. No text, no letters, no logos, no badge text, no "
           "watermark. Vertical 4:5.")
FIM_LUGAR = ("ENVIRONMENT REFERENCE: completely EMPTY of people, no characters, no hands. No text, no letters, no readable "
             "signs, no logos, no watermark. Vertical 9:16, eye-level camera, the whole space readable.")

# Lugar SOCIAL nunca vazio (festa, bar, café, salão, loja, rua, sala de espera; receitas/seedance-erros.md 16ai): gere o vazio
# com FIM_LUGAR e depois EDITE para <LUGAR>_VIVO (anexo = o vazio) com FIM_LUGAR_VIVO + a lista de figurantes do lugar (grupo,
# área, ação), deixando livres os lugares e caminhos dos protagonistas. O prompt do take leva o bloco "BACKGROUND LIFE".
# Exemplo completo: moldes/seedance/exemplos/ia13/imagens_ia13.py (CENARIOS_VIVOS) e takes_ia13.py (FIGURANTES).
# FIM_LUGAR vazio fica só para lugar PRIVADO (quarto, banheiro, consultório).
FIM_LUGAR_VIVO = ("ENVIRONMENT REFERENCE: keep this EXACT same place, camera and light; ADD ONLY the everyday people of the place in "
                  "the background and at the sides, each busy with an action of their own, none looking at the camera, softly out "
                  "of focus; the hero spots and the paths of the main characters stay EMPTY and free. No text, no letters, no "
                  "readable signs, no logos, no watermark. Vertical 9:16.")

PERSONAGENS = {
    "LUC": ("LUCAS, 28, white Brazilian office analyst, shy, kind and anxious. SHAPE DESIGN: a tall skinny noodle-like "
            "RECTANGLE body with slightly slumped narrow shoulders, long thin neck and long arms, an OVAL head a bit too "
            "big for the body, big round worried brown eyes, a long friendly nose, ears that stick out a little, cheeks "
            "that blush pink easily; a tuft of messy dark-brown wavy hair on top; light stubble. A nervous lopsided "
            "half-smile.",
            "light sky-blue long-sleeve button-up office shirt, slightly too big for him, navy chinos, brown belt and brown "
            "shoes, a plain lanyard with a blank white badge"),
    # 06/12 v2 (usuário): "bem mais atrativa aos olhos masculinos, padrão de beleza". v1 (redonda) em imagens_up/_v1/
    "BIA": ("BIA, 26, white Brazilian coworker, the office's beautiful girl: warm, charming and confident. DESIGN: a "
            "conventionally beautiful stylised leading lady, like the most attractive heroines of Pixar and Disney animated "
            "films, kept in the same 3D animated world as the caricatured cast: a slim elegant figure with a graceful "
            "hourglass silhouette, a long graceful neck and long legs; a heart-shaped face with high cheekbones, big "
            "almond-shaped honey-hazel eyes with long dark lashes, elegant arched eyebrows, a delicate small nose with a few "
            "light freckles, full rosy lips, smooth glowing skin; long voluminous glossy wavy copper-chestnut hair falling "
            "past her shoulders, partly pinned up at the back; a captivating confident smile. Tasteful and elegant.",
            "a fitted mustard-yellow short-sleeve silk blouse tucked into high-waisted cream tailored trousers, a thin gold "
            "belt, small gold hoop earrings, nude pointed flats"),
    "CAI": ("CAIO, 33, Lucas's older brother, relaxed and cocky-in-a-nice-way. SHAPE DESIGN: a big SQUARE: a square block "
            "head with a wide square jaw, a full groomed dark beard, a dark-brown buzz cut, small confident eyes under thick "
            "eyebrows, a broad upside-down TRIANGLE torso with big shoulders and big hands on short legs. Clearly the same "
            "family as Lucas (same brown eyes and nose shape, but chunkier).",
            "olive-green twill jacket over a white t-shirt, dark jeans, brown boots"),
    "REG": ("DONA REGINA, 50, the strict but fair office manager. SHAPE DESIGN: a tall narrow RECTANGLE with sharp corners: "
            "a long rectangular face, a sharp pointed nose, thin straight eyebrows, a tight flat mouth, short neat "
            "silver-grey hair like a helmet, big RED rectangular glasses that dominate the face; very upright posture.",
            "a boxy mid-grey blazer with sharp shoulders, white blouse, grey pencil skirt, black low heels"),
}

LUGARES = {
    "BANH": "An office restroom: sea-green square wall tiles, a white sink counter with a wide wall mirror, a grey toilet-stall "
            "door on the right, a small high frosted window letting in daylight, a paper-towel dispenser, light-grey floor.",
    "OPEN": "An open-plan office of a small Brazilian company: rows of light-wood desks with chunky monitors, rolling chairs, "
            "potted plants and little personal objects on the desks (mugs, pencil cups, desk calendars, a small desk fan), big "
            "windows along the LEFT wall with warm daylight, a central aisle running away from the camera, a glass-walled "
            "meeting room visible at the far end.",
    "REUN": "A glass-walled meeting room: a long white table with chairs on both sides, a big wall TV at the LEFT end of the "
            "table, a window with blinds on the right, a coffee thermos and paper cups on a side cabinet.",
    "APTO": "Lucas's small rented apartment living room at night: a worn grey sofa with a crocheted blanket, a small TV on a "
            "low cabinet, a lamp with a warm light, a window with city lights, a little messy (a mug, a pizza box).",
    "APBH": "The small bathroom of Lucas's apartment: white subway tiles, a small sink with a round mirror and a cabinet, a "
            "shower curtain with a simple pattern, a towel on a hook, warm light.",
    "ELEV": "The inside of an old office-building elevator: brushed metal walls, a handrail, a mirror on the back wall, a "
            "panel of round floor buttons, a ceiling light.",
    "RUA": "A sunny tree-lined street in front of a small office building in a Brazilian city: a sidewalk with Portuguese "
           "stone pattern, a parked small hatchback car, trees, a bakery on the corner, warm late-afternoon light.",
}

OBJETOS = {
    "DEO": "Product reference: a natural stick deodorant in a SAGE-GREEN cardboard push-up tube, closed with its cap, a simple "
           "cream paper label with a small green leaf drawing (no readable text), standing upright on a plain warm light-grey "
           "background, soft studio light.",
    "DEO_ABERTO": "Product reference: the same natural stick deodorant in a SAGE-GREEN cardboard push-up tube, cap off and "
                  "lying beside it, the creamy off-white deodorant stick pushed up a little, plain warm light-grey "
                  "background, soft studio light.",
    "PROD": "Product hero shot: the natural stick deodorant in a SAGE-GREEN cardboard push-up tube standing on a small wooden "
            "block, surrounded by a few fresh green leaves and a sprig of rosemary, soft warm light, shallow depth of field, "
            "plain warm background.",
}
FIM_OBJ = "No readable text, no letters, no logos, no watermark. Vertical 9:16."

# 06/12 v2 (usuário: "focar na geração de imagem primeiro"): cada cenário tem TUDO que os takes usam. Conferência:
#   BANH  t01/t10: a porta de ENTRADA do banheiro à vista (é nela que a Bia bate); cabines vazias e abertas
#   REUN  t03/t11: TV LIGADA com gráfico (ele aponta o gráfico)
#   APTO  t07/t08: porta da frente à vista e entreaberta (o Caio entra); sofá AZUL
#   APBH  t06/t09: prateleira cheia de desodorantes que falharam; chão livre para ele sentar
#   ELEV  t12:     visto do corredor pelas portas abertas (as portas fecham no fim)
#   RUA   t13:     NOITE, restaurante aconchegante, carro do Lucas no meio-fio
#   DEO/DEO_ABERTO/PROD: o produto REAL (foto do site anexada), não um tubo genérico
LUGARES_V2 = {
    # 06/12 v3: a v2 "parece banheiro de casa" (porta de madeira, uma pia, flores, privadas à mostra)
    "BANH": "The men's restroom of a CORPORATE OFFICE building, clearly a commercial public restroom, not a home bathroom: a "
            "long grey stone counter with THREE identical sinks and automatic chrome taps under one long wall mirror, wall "
            "soap dispensers, a stainless-steel hand dryer and a paper-towel dispenser; on the right, a row of identical "
            "floor-to-ceiling grey laminate toilet-stall partitions with their doors standing open (only the partitions and "
            "open doors visible, nobody inside); large square sea-green and grey wall tiles, a grey speckled commercial floor "
            "with a floor drain, recessed rectangular fluorescent ceiling panels with cool light; on the LEFT wall, big and "
            "obvious in the frame, the restroom's MAIN ENTRANCE door to the corridor: a heavy grey-painted commercial door "
            "with a metal push plate, a metal kick plate and a door-closer arm at the top, a small men's-room pictogram "
            "plate (no text), also visible in the mirror. Clean, functional, slightly impersonal, no flowers, no decor, no "
            "towels, no home items.",
    "REUN": "A glass-walled meeting room: a long white table with chairs on both sides, a big wall TV at the LEFT end of the "
            "table that is SWITCHED ON and glowing brightly, its screen filled with a simple colourful business chart (big "
            "bold bars rising from left to right and a rising line, bright blue, green and orange, no readable text or "
            "numbers); a window with blinds on the right, glass walls towards the office, a coffee thermos and paper cups "
            "on a side cabinet.",
    "APTO": "Lucas's small rented apartment living room in the late afternoon, warm golden light through the window: the "
            "apartment's FRONT DOOR clearly visible on the left side of the room, a wooden door standing half OPEN onto the "
            "building hallway; a worn BLUE sofa with cushions and a crocheted blanket in the middle of the room; a small TV "
            "on a low cabinet, a floor lamp, a bookshelf, a small open kitchen corner; a little messy (a mug, a pizza box).",
    "APBH": "The small bathroom of Lucas's apartment in bright, cool, clean morning light: white subway tiles, a sink with a "
            "wide mirror, a glass shelf under the mirror CROWDED with many different deodorant sprays, roll-ons and body "
            "sprays (everything he has tried, generic shapes, no readable labels), a towel on a hook, a shower curtain, and "
            "enough empty tiled floor in front of the sink for a person to sit on the floor with his back against the wall.",
    "ELEV": "An old office-building elevator seen from the hallway, straight on: its brushed-steel sliding DOORS are wide OPEN "
            "and frame the inside of the lift (brushed metal walls, a handrail, a warm ceiling light, a back wall mirror), "
            "room for two people standing side by side facing out; a panel of round call buttons beside the doors; the "
            "hallway floor in the foreground.",
    "RUA": "A street at NIGHT in a Brazilian city, in front of a small cosy restaurant: a warmly glowing restaurant facade with "
           "big windows, warm light spilling onto the sidewalk, a striped awning, string lights, potted plants by the "
           "entrance (no readable sign text); a sidewalk with the Portuguese wavy stone pattern; a small compact car parked "
           "at the kerb right in front; yellow streetlights, trees, soft city lights in the background.",
}
_REAL = ("Image 1 is a photo of the REAL product: keep EXACTLY its shape, proportions, colours (beige top half, dark forest "
         "green bottom), label layout, the 'O Aristocrata' logo, the big 'FRESCOR DA MATA' title, the small text and the "
         "illustrated mascot exactly as in the photo; do not invent or change any text. ")
OBJETOS_V2 = {
    "DEO": _REAL + "Product reference: the product standing upright, closed with its cap, on a plain warm light-grey "
                   "background, soft studio light, rendered cleanly so it fits a 3D animated film. Vertical 9:16.",
    "DEO_ABERTO": _REAL + "Product reference: the same product with its cap removed and lying beside it, the creamy off-white "
                          "deodorant stick pushed up a little out of the tube, plain warm light-grey background, soft studio "
                          "light. Vertical 9:16.",
    "PROD": _REAL + "Product hero shot: the product standing upright on a mossy stone, wet green leaves around it, raindrops "
                    "on the tube and on the leaves, a softly blurred green forest behind, soft fresh morning light after the "
                    "rain, shallow depth of field, in the warm storybook look of a 3D animated film. Vertical 9:16.",
}


def banh_v3():
    return [{"codigo": "BANH", "anexos": [], "prompt": f"{LUGARES_V2['BANH']}\n{UP_LUGAR}\n{FIM_LUGAR}"}]


def cenarios_v2():
    ims = [{"codigo": c, "anexos": [], "prompt": f"{d}\n{UP_LUGAR}\n{FIM_LUGAR}"} for c, d in LUGARES_V2.items()]
    ims += [{"codigo": c, "anexos": ["../marca/deo_1un.png"], "prompt": d} for c, d in OBJETOS_V2.items()]
    return ims


def e1():
    ims = [{"codigo": c, "anexos": [], "formato": "4:5", "prompt": f"Character {d}\nOutfit: {o}.\n{UP}\n{FIM_RET}"}
           for c, (d, o) in PERSONAGENS.items()]
    ims += [{"codigo": c, "anexos": [], "prompt": f"{d}\n{UP_LUGAR}\n{FIM_LUGAR}"} for c, d in LUGARES.items()]
    ims += [{"codigo": c, "anexos": [], "prompt": f"{d}\nStyled to fit a 3D animated film in the art style of Pixar's "
                                                   f"\"Up\": simple soft shapes, painterly finish.\n{FIM_OBJ}"}
            for c, d in OBJETOS.items()]
    return ims


def folha(cod_ret, roupa, extra=""):
    return ("The character in image 1 is the approved design: keep the face, head shape, body shape, proportions, hair, "
            "colours and the exact same 3D animated art style (Pixar's \"Up\" look) EXACTLY.\n"
            "Create a CHARACTER REFERENCE SHEET: one horizontal image with THREE panels side by side on a plain warm "
            "light-grey seamless background, same soft even light in all panels:\n"
            "- PANEL 1 (left): close-up of the FACE, facing the camera, neutral relaxed expression.\n"
            "- PANEL 2 (middle): FULL BODY from the FRONT, head to shoes, but CROPPED AT THE NECK: NO head, no face.\n"
            "- PANEL 3 (right): FULL BODY from the BACK, head to shoes (back of the head and hair visible, no face).\n"
            "The face appears ONLY ONCE, in panel 1. Same outfit in panels 2 and 3, standing, arms relaxed, the caricatured "
            f"body proportions of the design kept exactly.\nOUTFIT: {roupa}.{extra}\n"
            "No text, no labels, no numbers, no logos, no watermark. Horizontal 16:9.")


def e2():
    a = lambda c: [f"{OUT}/{c}.jpg"]
    ims = [{"codigo": f"F_{c}", "anexos": a(c), "formato": "16:9", "prompt": folha(c, PERSONAGENS[c][1], " The clothes are CLEAN.")}
           for c in PERSONAGENS]
    ims.append({"codigo": "F_LUA", "anexos": a("LUC"), "formato": "16:9", "prompt": folha(
        "LUC", "at home: a heather-grey t-shirt a bit stretched at the collar, navy shorts, grey socks, blue flip-flops")})
    ims.append(mancha2())
    return ims


def mancha2():
    """06/12 (v2): camisa ENCHARCADA + vapor verde contínuo saindo dos sovacos (a v1 tinha manchas pequenas e,
    no vídeo, a fumaça saía em baforadas, "parece que ele tá peidando pelo sovaco")."""
    return {"codigo": "MANCHA2", "anexos": [f"{OUT}/LUC.jpg"], "prompt": (
        "The character in image 1 is the approved design: keep him EXACTLY (face, body shape, proportions, art style).\n"
        "SHIRT AND SMELL REFERENCE: medium shot of him from the waist up, his arms held slightly away from the body, "
        "wearing his light sky-blue button-up office shirt COMPLETELY SOAKED WITH SWEAT under the arms: huge dark "
        "soaking-wet patches that start in both armpits and spread down both sides of the shirt to the waist and onto the "
        "chest, the wet cloth darker blue, glistening, clinging to his skinny ribs, a few drops of sweat dripping from the "
        "soaked fabric at the armpits; sweat beads on his forehead. From the soaked armpits a STEADY, gentle stream of thin "
        "translucent neon-green cartoon stink vapour keeps rising and curling slowly upwards, like the steam rising from a "
        "hot cup of coffee or cartoon stink lines: continuous wavy wisps, soft and constant, never a burst, puff or jet, "
        "never a cloud; the vapour stays thin and fades a short way above his shoulders. The shirt itself is wet blue, never "
        "green. An embarrassed, nervous face. Plain warm light-grey background.\n" + UP +
        "\nNo text, no logos, no watermark. Vertical 9:16.")}


def mancha3():
    """06/12 (v3): a mancha da v2 ia até a barriga; o usuário quer o suor SÓ nas axilas (molhado e escuro, mas localizado)."""
    return {"codigo": "MANCHA3", "anexos": [f"{OUT}/LUC.jpg"], "prompt": (
        "The character in image 1 is the approved design: keep him EXACTLY (face, body shape, proportions, art style).\n"
        "SHIRT AND SMELL REFERENCE: medium shot of him from the waist up, his arms held slightly away from the body, "
        "wearing his light sky-blue button-up office shirt with very WET, dark SWEAT PATCHES ONLY IN THE ARMPITS: on each "
        "side one dark soaking-wet oval patch, about the size of his open hand, centred right in the armpit, covering the "
        "underarm, a little of the inner sleeve and the very top of the side of the chest, glistening wet with a clear "
        "edge, one drop of sweat dripping from each armpit. The patches stop well ABOVE the elbow line: the rest of the "
        "shirt (chest, belly, sides, back, waist) is completely DRY, clean and light blue. Sweat beads on his forehead. "
        "From the wet armpits a STEADY, gentle stream of thin translucent neon-green cartoon stink vapour keeps rising "
        "and curling slowly upwards, like the steam rising from a hot cup of coffee: continuous wavy wisps, soft and "
        "constant, never a burst, puff or jet, never a cloud; the vapour stays thin and fades a short way above his "
        "shoulders. The shirt is wet blue, never green. Navy chinos, brown belt. An embarrassed, nervous face. Plain "
        "warm light-grey background.\n" + UP + "\nNo text, no logos, no watermark. Vertical 9:16.")}


def mancha4():
    """06/12 (v4): a mancha escura da v3 virou "camisa suja de merda" no vídeo; volta o tom de PANO MOLHADO da v2
    (azul médio, um pouco brilhante), mas só nas axilas."""
    return {"codigo": "MANCHA4", "anexos": [f"{OUT}/LUC.jpg", f"{OUT}/MANCHA2.jpg"], "prompt": (
        "The character in image 1 is the approved design: keep him EXACTLY (face, body shape, proportions, art style).\n"
        "SHIRT AND SMELL REFERENCE: medium shot of him from the waist up, his arms held slightly away from the body, "
        "wearing his light sky-blue button-up office shirt with WET SWEAT PATCHES ONLY IN THE ARMPITS. The wet patches "
        "have EXACTLY the colour and look of the wet fabric in image 2: just a slightly darker, medium sky-blue shade of "
        "the same shirt colour, exactly how light-blue cotton looks when it is wet with water, soft and a little glossy, "
        "with a soft edge; NOT navy, NOT dark, NOT brown, NOT olive, NOT grey, NOT yellow, NOT dirty. Unlike image 2, the "
        "patches are SMALL: one oval patch about the size of his open hand centred in each armpit, covering only the "
        "underarm and a little of the inner sleeve; the rest of the shirt (chest, belly, sides, back) is completely DRY "
        "and clean. One small clear drop of sweat at each armpit. Sweat beads on his forehead. From the wet armpits a "
        "STEADY, gentle stream of thin translucent neon-green cartoon stink vapour keeps rising slowly upwards, like the "
        "steam from a hot cup of coffee, starting just above the armpits and never touching or tinting the shirt. Navy "
        "chinos, brown belt. An embarrassed, nervous face. Plain warm light-grey background.\n" + UP +
        "\nNo text, no logos, no watermark. Vertical 9:16.")}


def mancha5():
    """06/12 (v5): a v4 ficou quase sem mancha. EDIÇÃO da MANCHA2 (cor de molhado aprovada): só encolhe as manchas."""
    return {"codigo": "MANCHA5", "anexos": [f"{OUT}/MANCHA2.jpg"], "prompt": (
        "Edit image 1 and change ONLY the size of the wet sweat patches on the shirt. Keep everything else exactly the same: "
        "the character, face, pose, expression, art style, light, background, the green vapour wisps and the sweat drops. "
        "Keep the wet patches the SAME clearly visible wet-fabric colour as in image 1 (the darker medium blue of wet "
        "cotton, glistening), but make them much SMALLER: only one oval patch about the size of his open hand centred in "
        "each armpit, covering the underarm and a little of the inner sleeve and the very top of the side of the chest. "
        "Remove all the wetness from the chest, belly, lower sides and waist: those areas become dry, clean light sky-blue "
        "like the rest of the shirt. No text, no logos, no watermark. Vertical 9:16.")}


def salvar(nome, ims):
    lote = {"nome": f"ia11-{nome}", "saida": OUT, "formato": "9:16", "conversa_por_imagem": True, "modelo": "",
            "pausa_s": [6, 14], "chats": [{"nome": nome, "anexos": [], "contexto": "", "imagens": ims}]}
    (SEED / f"lote-{nome}.json").write_text(json.dumps(lote, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"lote-{nome}.json: {len(ims)} imagens ({', '.join(i['codigo'] for i in ims)})")


def revisao():
    from PIL import Image, ImageDraw, ImageFont
    im_dir = SEED / OUT
    f = ImageFont.truetype(str(Path(__file__).resolve().parents[3] / "fontes/Montserrat-Black.ttf"), 26)

    def folha_img(cods, h, nome, por_linha):
        ims = [(c, Image.open(im_dir / f"{c}.jpg")) for c in cods if (im_dir / f"{c}.jpg").exists()]
        ims = [(c, i.resize((int(i.width * h / i.height), h))) for c, i in ims]
        linhas = [ims[k:k + por_linha] for k in range(0, len(ims), por_linha)]
        W = max(sum(i.width for _, i in l) + 10 * len(l) for l in linhas)
        out = Image.new("RGB", (W, (h + 10) * len(linhas)), "white")
        y = 0
        for l in linhas:
            x = 0
            for c, i in l:
                out.paste(i, (x, y))
                ImageDraw.Draw(out).text((x + 8, y + 6), c, font=f, fill="white", stroke_width=3, stroke_fill="black")
                x += i.width + 10
            y += h + 10
        out.save(SEED / nome, quality=88)
        print(nome)
    folha_img(list(PERSONAGENS), 520, "revisao_up_retratos.jpg", 4)
    folha_img([f"F_{c}" for c in PERSONAGENS] + ["F_LUA"], 360, "revisao_up_fichas.jpg", 2)
    folha_img(list(LUGARES) + list(OBJETOS) + ["MANCHA3"], 520, "revisao_up_cenarios.jpg", 6)


if __name__ == "__main__":
    if "--revisao" in sys.argv:
        revisao()
    elif "--banh3" in sys.argv:
        salvar("up-banh3", banh_v3())
    elif "--cenarios2" in sys.argv:
        salvar("up-cen2", cenarios_v2())
    elif "--mancha5" in sys.argv:
        salvar("up-mancha5", [mancha5()])
    elif "--mancha4" in sys.argv:
        salvar("up-mancha4", [mancha4()])
    elif "--mancha3" in sys.argv:
        salvar("up-mancha3", [mancha3()])
    elif "--mancha2" in sys.argv:
        salvar("up-mancha2", [mancha2()])
    else:
        (SEED / OUT).mkdir(exist_ok=True)
        salvar("up-e1", e1())
        salvar("up-e2", e2())
