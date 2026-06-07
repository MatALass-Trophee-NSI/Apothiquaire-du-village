#Projet : L'apothicaire du village
#Auteurs : Ligman, Zihna, Rudy, Ezechiel
class DayManager:
    """
Systeme pour gerer les jours dans le jeu
    """

    def __init__(self):
        self.jour_actuel = 1
        self.patients_traites_aujourd_hui = []

    def nouveau_jour(self):
        """
        Passe au jour suivant
        """
        self.jour_actuel += 1
        self.patients_traites_aujourd_hui = []

    def patient_traite(self, patient_id):
        """
        Marque un patient comme traité aujourd'hui
        """
        if patient_id not in self.patients_traites_aujourd_hui:
            self.patients_traites_aujourd_hui.append(patient_id)

    def reset(self):
        """
        Réinitialise complètement le gestionnaire

        Utilisé quand on démarre une nouvelle partie.
        Retour au jour 1 avec aucun patient traité.
        """
        self.jour_actuel = 1
        self.patients_traites_aujourd_hui = []