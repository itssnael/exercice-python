import os
import re
from deep_translator import GoogleTranslator
from huggingface_hub import InferenceClient
from youtube_transcript_api import YouTubeTranscriptApi

# Renseigne ton token Hugging Face ici (ou configure-le dans tes variables d'environnement)
HF_TOKEN = os.getenv("HF_TOKEN")
youtube_url = "https://www.youtube.com/watch?v=vgncj7MJbVU"


def extraire_video_id(url):
    """Extrait l'ID d'une vidéo YouTube à partir de son URL."""
    video_id_regex = r"(?:v=|/)([0-9A-Za-z_-]{11}).*"
    match = re.search(video_id_regex, url)
    if match:
        return match.group(1)
    else:
        return None


def traduire_texte_long(texte, langue_cible="fr", taille_max=4500):
    """Traduit un texte long en le découpant en morceaux,
    car les services de traduction limitent la taille des requêtes."""
    morceaux = [texte[i : i + taille_max] for i in range(0, len(texte), taille_max)]
    traducteur = GoogleTranslator(source="auto", target=langue_cible)
    morceaux_traduits = [traducteur.translate(morceau) for morceau in morceaux]
    return " ".join(morceaux_traduits)


def resumer_texte_hf(texte, max_caracteres_chunk=4000):
    """Résume un texte long en utilisant l'API d'inférence de Hugging Face.
    Si le texte est trop long, il est découpé et résumé par morceaux."""
    client = InferenceClient(token=HF_TOKEN)
    # Découpage du texte s'il dépasse la taille maximale pour éviter de saturer le contexte du modèle
    morceaux = [
        texte[i : i + max_caracteres_chunk]
        for i in range(0, len(texte), max_caracteres_chunk)
    ]
    resumes_intermediaires = []
    # Utilisation d'un modèle performant et ouvert pour structurer le résumé
    model_id = "Qwen/Qwen2.5-7B-Instruct"
    print(
        f"Génération du résumé avec Hugging Face ({len(morceaux)} partie(s) à traiter)..."
    )
    for idx, morceau in enumerate(morceaux):
        prompt = (
            "Fais un résumé clair, concis et structuré en français du texte suivant. "
            "Va droit à l'essentiel et extrait les points clés sous forme de liste à puces :\n\n"
            f"{morceau}"
        )
        try:
            response = client.chat.completions.create(
                model=model_id,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=500,
                temperature=0.3,  # Température basse pour un résumé plus factuel et fidèle
            )
            resume_segment = response.choices[0].message.content
            resumes_intermediaires.append(resume_segment)
        except Exception as e:
            print(f"! Erreur lors du résumé de la partie {idx + 1}: {e}")
    # Si on a plusieurs morceaux résumés, on peut faire une synthèse globale
    if len(resumes_intermediaires) > 1:
        print("Synthèse globale des résumés intermédiaires...")
        synthese_prompt = (
            "Voici les résumés des différentes parties d'une vidéo. "
            "Fais-en une synthèse globale, cohérente et structurée en français :\n\n"
            + "\n\n".join(resumes_intermediaires)
        )
        try:
            response = client.chat.completions.create(
                model=model_id,
                messages=[{"role": "user", "content": synthese_prompt}],
                max_tokens=600,
                temperature=0.4,
            )
            return response.choices[0].message.content
        except Exception as e:
            print(f"! Erreur lors de la synthèse globale: {e}")
            return "\n\n".join(resumes_intermediaires)
    return (
        resumes_intermediaires[0]
        if resumes_intermediaires
        else "Impossible de générer le résumé."
    )


def sauvegarder_dans_fichier_txt(contenu, nom_fichier="resume_video.txt"):
    """Sauvegarde un contenu texte dans un fichier au format .txt (encodage UTF-8)."""
    try:
        with open(nom_fichier, "w", encoding="utf-8") as f:
            f.write(contenu)
        print(f"\nLe résumé a été sauvegardé avec succès dans le fichier: {nom_fichier}")
    except Exception as e:
        print(f"\nX Erreur lors de la sauvegarde du fichier: {e}")


video_id = extraire_video_id(youtube_url)
if video_id:
    ytt_api = YouTubeTranscriptApi()
    transcript_list = ytt_api.list(video_id)
    transcript_text = None
    try:
        # 1. Essayer de trouver une transcription déjà en français
        transcript = transcript_list.find_transcript(["fr"])
        fetched_transcript = transcript.fetch()
        transcript_text = "\n".join([s.text for s in fetched_transcript])
        print("Transcription déjà disponible en français.")
    except Exception:
        try:
            # 2. Essayer la traduction native de YouTube
            original_transcript = transcript_list.find_transcript(
                [t.language_code for t in transcript_list]
            )
            transcript = original_transcript.translate("fr")
            fetched_transcript = transcript.fetch()
            transcript_text = "\n".join([s.text for s in fetched_transcript])
            print(
                f"Traduction automatique YouTube depuis '{original_transcript.language_code}'."
            )
        except Exception:
            # 3. Fallback: récupérer la transcription originale et la traduire avec deep-translator
            print(
                "Traduction YouTube indisponible, utilisation de deep-translator en secours."
            )
            original_transcript = transcript_list.find_transcript(
                [t.language_code for t in transcript_list]
            )
            fetched_transcript = original_transcript.fetch()
            texte_original = "\n".join([s.text for s in fetched_transcript])
            transcript_text = traduire_texte_long(texte_original, langue_cible="fr")

    print("\n=== TRANSCRIPTION COMPLÈTE ===")
    print(
        transcript_text[:1000] + "\n... (tronqué pour l'affichage) ..."
    )  # Affiche un extrait du texte complet

    # --- Étape complémentaire: Résumé ---
    print("\n===============================")
    print("Début de la phase de résumé...")
    print("===============================\n")
    resume_final = resumer_texte_hf(transcript_text)
    print("\n=== RÉSUMÉ DE LA VIDÉO ===")
    print(resume_final)

    # --- Phase de Sauvegarde dans un fichier .txt ---
    nom_du_fichier = f"resume_{video_id}.txt"
    sauvegarder_dans_fichier_txt(resume_final, nom_fichier=nom_du_fichier)
else:
    print("Impossible d'extraire l'ID de la vidéo.")