import os
from huggingface_hub import InferenceClient
from PIL import Image

# 1. Configurer le client API
# Remplace par ton jeton Hugging Face ("hf_...")
# HF_TOKEN = "VOTRE_TOKEN_HUGGING_FACE"
HF_TOKEN = os.getenv("HF_TOKEN")  # Récupération de la clé
client = InferenceClient(
    token=HF_TOKEN,
    model="google/vit-base-patch16-224",  # Modèle de classification d'images
)


def classifier_image(chemin_image: str):
    """Envoie le chemin de l'image directement à l'API."""
    try:
        # Passer directement la chaîne 'chemin_image' (ex: "./mes_images/chat.jpg")
        resultats = client.image_classification(chemin_image)
        # Récupération de la meilleure prédiction
        top_prediction = resultats[0]
        return top_prediction["label"], top_prediction["score"]
    except Exception as e:
        print(f"Erreur lors du traitement de {chemin_image}: {e}")
        return None, None


def analyser_dossier(dossier_images: str, seuil_confiance: float = 0.5):
    """Parcourt un dossier et classifie toutes les images JPG/PNG."""
    if not os.path.exists(dossier_images):
        print(f"Le dossier '{dossier_images}' n'existe pas.")
        return

    extensions_valides = (".jpg", ".jpeg", ".png", ".webp")
    print(f"\n--- Analyse du dossier: {dossier_images} ---")
    for fichier in os.listdir(dossier_images):
        if fichier.lower().endswith(extensions_valides):
            chemin_complet = os.path.join(dossier_images, fichier)
            label, score = classifier_image(chemin_complet)
            if label and score:
                pct = round(score * 100, 1)
                # Vérification du seuil de confiance
                statut = "Fiable" if score >= seuil_confiance else "Incertain"
                print(f"{fichier:<20} {label} ({pct}%) [{statut}]")


# Exécution
if __name__ == "__main__":
    analyser_dossier("./mes_images", seuil_confiance=0.6)


## 2ème partie python

import os
import shutil
from huggingface_hub import InferenceClient

# 1. Récupération du token via variable d'environnement
HF_TOKEN = os.environ.get("HF_TOKEN") or "hf_VOTRE_TOKEN_ICI"
client = InferenceClient(
    token=HF_TOKEN,
    model="google/vit-base-patch16-224",
)


def classifier_image(chemin_image: str):
    """Envoie le chemin de l'image à l'API HF et retourne le label et le score."""
    try:
        resultats = client.image_classification(chemin_image)
        top_prediction = resultats[0]
        return top_prediction["label"], top_prediction["score"]
    except Exception as e:
        print(f"X Erreur lors du traitement de {chemin_image}: {e}")
        return None, None


def nettoyer_nom_dossier(nom: str) -> str:
    """Nettoie le label pour éviter les erreurs de chemin de fichier."""
    nettoye = nom.replace(",", "").replace("/", "-").replace(" ", "_").lower()
    return nettoye


def trier_et_ranger_images(dossier_source: str, seuil_confiance: float = 0.6):
    """Parcourt un dossier, classifie les images et les déplace dans des sous-dossiers par catégorie."""
    if not os.path.exists(dossier_source):
        print(f"Le dossier '{dossier_source}' n'existe pas.")
        return

    extensions_valides = (".jpg", ".jpeg", ".png", ".webp")
    print(f"\n--- Début du tri automatique dans: {dossier_source} ---")
    for fichier in os.listdir(dossier_source):
        chemin_complet = os.path.join(dossier_source, fichier)
        # Ignorer les sous-dossiers déjà créés
        if os.path.isdir(chemin_complet):
            continue
        if fichier.lower().endswith(extensions_valides):
            label, score = classifier_image(chemin_complet)
            if label and score:
                pct = round(score * 100, 1)
                # Choisir le dossier de destination selon la confiance
                if score >= seuil_confiance:
                    nom_dossier = nettoyer_nom_dossier(label)
                    dossier_destination = os.path.join(dossier_source, nom_dossier)
                else:
                    dossier_destination = os.path.join(dossier_source, "a_verifier")

                # Créer le dossier s'il n'existe pas encore
                os.makedirs(dossier_destination, exist_ok=True)
                # Déplacer l'image
                chemin_destination = os.path.join(dossier_destination, fichier)
                shutil.move(chemin_complet, chemin_destination)
                print(
                    f"{fichier:<20} Dossier: [{os.path.basename(dossier_destination)}] ({label} - {pct}%)"
                )


if __name__ == "__main__":
    trier_et_ranger_images("./mes_images", seuil_confiance=0.6)


## 3ème partie python
import os
import shutil
from huggingface_hub import InferenceClient

# 1. Configuration du client API Hugging Face
HF_TOKEN = os.environ.get("HF_TOKEN") or "hf_VOTRE_TOKEN_ICI"
client = InferenceClient(
    token=HF_TOKEN,
    model="google/vit-base-patch16-224",
)

# 2. Dictionnaire des grandes familles d'images (mots-clés en anglais)
CORRESPONDANCES_CATEGORIES = {
    "animaux": [
        "cat",
        "dog",
        "bird",
        "lion",
        "tiger",
        "bear",
        "elephant",
        "wolf",
        "fox",
        "rabbit",
        "mouse",
        "hamster",
        "horse",
        "zebra",
        "cow",
        "bull",
        "sheep",
        "goat",
        "pig",
        "monkey",
        "ape",
        "gorilla",
        "panda",
        "frog",
        "snake",
        "lizard",
        "turtle",
        "fish",
        "shark",
        "whale",
        "dolphin",
        "eagle",
        "owl",
        "parrot",
        "penguin",
        "duck",
        "goose",
        "swan",
        "butterfly",
        "spider",
    ],
    "vehicules": [
        "car",
        "automobile",
        "sports car",
        "race car",
        "convertible",
        "cab",
        "taxi",
        "minivan",
        "truck",
        "bus",
        "train",
        "tram",
        "bicycle",
        "motorcycle",
        "moped",
        "scooter",
        "airplane",
        "aircraft",
        "helicopter",
        "ship",
        "boat",
        "canoe",
        "kayak",
        "speedboat",
        "submarnine",
        "tractor",
        "fire engine",
        "ambulance",
    ],
    "nourriture": [
        "apple",
        "banana",
        "orange",
        "lemon",
        "strawberry",
        "grape",
        "pineapple",
        "pizza",
        "burger",
        "cheeseburger",
        "hotdog",
        "sandwich",
        "bread",
        "cake",
        "ice cream",
        "cookie",
        "chocolate",
        "soup",
        "salad",
        "pasta",
        "spaghetti",
        "steak",
        "sushi",
        "egg",
        "cheese",
        "pretzel",
        "bagel",
        "muffin",
        "donut",
    ],
    "vetements": [
        "shirt",
        "t-shirt",
        "jersey",
        "suit",
        "dress",
        "skirt",
        "pants",
        "jeans",
        "coat",
        "jacket",
        "sweater",
        "hoodie",
        "shoe",
        "sneaker",
        "boot",
        "sandal",
        "hat",
        "cap",
        "helmet",
        "glove",
        "sunglasses",
        "glasses",
        "backpack",
        "handbag",
        "purse",
        "wallet",
        "tie",
        "scarf",
        "sock",
    ],
    "electronique": [
        "laptop",
        "notebook",
        "computer",
        "desktop",
        "monitor",
        "screen",
        "keyboard",
        "mouse",
        "phone",
        "cellular",
        "smartphone",
        "tablet",
        "television",
        "tv",
        "camera",
        "headphone",
        "earphone",
        "speaker",
        "printer",
        "router",
        "gamepad",
        "joystick",
    ],
    "mobilier": [
        "chair",
        "armchair",
        "sofa",
        "couch",
        "table",
        "desk",
        "bed",
        "cabinet",
        "closet",
        "cupboard",
        "shelf",
        "bookcase",
        "lamp",
        "light",
        "clock",
        "mirror",
        "vase",
        "pillow",
        "blanket",
        "curtain",
        "trash can",
    ],
    "paysages": [
        "mountain",
        "hill",
        "valley",
        "river",
        "lake",
        "ocean",
        "sea",
        "beach",
        "desert",
        "forest",
        "jungle",
        "waterfall",
        "canyon",
        "cliff",
        "volcano",
        "island",
        "glacier",
        "cave",
        "plain",
        "savanna",
    ],
}


def classifier_image(chemin_image: str):
    """Envoie l'image à l'API et retourne le label d'origine et le score."""
    try:
        resultats = client.image_classification(chemin_image)
        top_prediction = resultats[0]
        return top_prediction["label"], top_prediction["score"]
    except Exception as e:
        print(f"X Erreur lors du traitement de {chemin_image}: {e}")
        return None, None


def obtenir_dossier_regroupe(label_brut: str) -> str:
    """Associe le label précis du modèle (ex: 'Egyptian cat')
    à un dossier générique (ex: 'animaux')."""
    label_lower = label_brut.lower()
    for categorie, mots_cles in CORRESPONDANCES_CATEGORIES.items():
        for mot_cle in mots_cles:
            if mot_cle in label_lower:
                return categorie
    return "autres"  # Si aucune catégorie spécifique ne correspond


def trier_et_regrouper_images(dossier_source: str, seuil_confiance: float = 0.5):
    """Parcourt un dossier, classifie les images et les regroupe par grandes familles."""
    if not os.path.exists(dossier_source):
        print(f"Le dossier '{dossier_source}' n'existe pas.")
        return

    extensions_valides = (".jpg", ".jpeg", ".png", ".webp")
    print(f"\n--- Début du tri regroupé dans: {dossier_source} ---")
    for fichier in os.listdir(dossier_source):
        chemin_complet = os.path.join(dossier_source, fichier)
        # Ignorer les répertoires existants
        if os.path.isdir(chemin_complet):
            continue
        if fichier.lower().endswith(extensions_valides):
            label_brut, score = classifier_image(chemin_complet)
            if label_brut and score:
                pct = round(score * 100, 1)
                # Vérification de la confiance
                if score >= seuil_confiance:
                    nom_dossier = obtenir_dossier_regroupe(label_brut)
                else:
                    nom_dossier = "a_verifier"

                # Création du dossier générique
                dossier_destination = os.path.join(dossier_source, nom_dossier)
                os.makedirs(dossier_destination, exist_ok=True)
                # Déplacement du fichier
                chemin_destination = os.path.join(dossier_destination, fichier)
                shutil.move(chemin_complet, chemin_destination)
                print(
                    f"{fichier:<20} [{nom_dossier.upper():<12}] Détecté: '{label_brut}' ({pct}%)"
                )


if __name__ == "__main__":
    trier_et_regrouper_images("./mes_images", seuil_confiance=0.5)