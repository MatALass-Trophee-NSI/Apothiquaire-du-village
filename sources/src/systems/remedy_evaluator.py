#Projet : L'apothicaire du village
#Auteurs : Ligman, Zihna, Rudy, Ezechiel

class RemedyEvaluator:
    """
    Évalue la qualité d'un remède selon le système 3 étoiles
    """

    @staticmethod
    def evaluate(plante_medicinale, plante_stabilisatrice, patient):
        """
        Évalue l'efficacité d'un remède

        Le système vérifie trois critères :
        -La plante médicinale est-elle appropriée pour cette maladie ?
        -Tous les symptômes sont-ils soignés ?
        -Les effets secondaires sont-ils neutralisés ?
        """

        if patient is None:
            return {
                "etoiles": 1,
                "symptomes_soignes": [],
                "symptomes_manques": [],
                "effets_secondaires_restants": [],
                "message": "Erreur : Patient introuvable",
                "patient_gueri": False
            }

        # Étape 1 : Vérifier si c'est la bonne plante médicinale
        plantes_correctes = patient.get("plantes_correctes", [])
        nom_plante_med = plante_medicinale.get("nom", "")
        est_bonne_plante_med = nom_plante_med in plantes_correctes

        # Étape 2 : Analyser les symptômes
        symptomes_patient = set(patient.get("symptomes", []))
        symptomes_soignes_par_plante = set(plante_medicinale.get("symptomes", []))

        symptomes_soignes = symptomes_patient & symptomes_soignes_par_plante
        symptomes_manques = symptomes_patient - symptomes_soignes
        patient_gueri = len(symptomes_manques) == 0

        # Étape 3 : Analyser les effets secondaires
        effets_secondaires_plante = set(plante_medicinale.get("effets_secondaires", []))
        proprietes_stabilisatrices = set(plante_stabilisatrice.get("proprietes_stabilisatrices", []))

        effets_neutralises = effets_secondaires_plante & proprietes_stabilisatrices
        effets_restants = effets_secondaires_plante - effets_neutralises


        # Cas 1 : Échec
        if not patient_gueri or not est_bonne_plante_med:
            if not est_bonne_plante_med:
                etoiles = 1
                message = "Cette plante ne convient pas pour cette maladie..."
            else:
                etoiles = 1
                message = "Le remède n'a pas soigné tous les symptômes..."

        # Cas 2 : Guérison partielle
        elif len(effets_restants) > 0:
            etoiles = 2
            message = "Le patient est guéri mais subit des effets secondaires."

        # Cas 3 : Guérison parfaite
        else:
            etoiles = 3
            message = "Remède parfait ! Le patient est guéri sans effets secondaires !"

        return {
            "etoiles": etoiles,
            "symptomes_soignes": list(symptomes_soignes),
            "symptomes_manques": list(symptomes_manques),
            "effets_secondaires_restants": list(effets_restants),
            "message": message,
            "patient_gueri": patient_gueri,
            "bonne_plante_medicinale": est_bonne_plante_med
        }