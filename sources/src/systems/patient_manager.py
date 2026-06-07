#Projet : L'apothicaire du village
#Auteurs : Ligman, Zihna, Rudy, Ezechiel
import json
import os
from src.utils import get_data_path


class PatientManager:
    """
    Gère la séquence des patients et leurs résultats

    Ce gestionnaire charge tous les patients depuis patients.json, et les gere.
    """

    def __init__(self):
        self.current_index = 0
        self.patient_results = {}
        self.all_patients = self.load_patients()

    def load_patients(self):
        """
        Charge tous les patients depuis patients.json

        Les patients sont triés par leur ordre d'apparition.
        Si on ne trouve pas le ficher retourne une liste vide.
        """
        try:
            json_path = get_data_path("patients.json")

            if not os.path.exists(json_path):
                return []

            with open(json_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                patients = data.get("patients", [])
                patients.sort(key=lambda p: p.get("ordre", 999))
                return patients

        except Exception as e:
            print(f"Erreur chargement patients.json : {e}")
            return []

    def get_current_patient(self):
        """
        Obtient le patient actuel dans la séquence
.
        """
        if 0 <= self.current_index < len(self.all_patients):
            return self.all_patients[self.current_index].copy()
        return None

    def can_visit_patient(self, patient):
        """
        Vérifie si un patient peut être consulté
        """
        if patient.get("type") == "pnj_recurrent":
            previous_visit = patient.get("visite_precedente_requise")

            if previous_visit:
                if self.patient_results.get(previous_visit) != "gueri":
                    return False

        return True

    def record_result(self, patient_id, result):
        """
        Enregistre le résultat d'un traitement

        Args:
            patient_id: Identifiant unique du patient
            result: "gueri", "ameliore", "aggrave", ou "echec"
        """
        self.patient_results[patient_id] = result

    def get_patient_result(self, patient_id):
        """
        Récupère le résultat d'un traitement précédent

        """
        return self.patient_results.get(patient_id)

    def next_patient(self):
        """
        Avance d'un patient dans la séquence
        """
        self.current_index += 1

    def has_more_patients(self):
        """Vérifie s'il reste des patients dans la séquence complète"""
        return self.current_index < len(self.all_patients)

    def get_total_patients(self):
        """Retourne le nombre total de patients dans le jeu"""
        return len(self.all_patients)

    def get_progress(self):
        """
        Calcule la progression dans la séquence complète

        """
        current = min(self.current_index + 1, len(self.all_patients))
        total = len(self.all_patients)
        return f"{current}/{total}"

    def reset(self):
        """
        Réinitialise complètement le gestionnaire

        Utilisé quand on démarre une nouvelle partie.
        Remet tous les compteurs à zéro et efface l'historique.
        """
        self.current_index = 0
        self.patient_results = {}

    def get_patients_for_day(self, jour):
        """
        Récupère tous les patients qui apparaissent un jour donné

        """
        available_patients = []

        for patient in self.all_patients:
            if patient.get("jour_apparition") == jour:
                if self.can_visit_patient(patient):
                    available_patients.append(patient)

        available_patients.sort(key=lambda p: p.get("ordre", 999))

        return available_patients

    def get_next_patient_for_day(self, jour, patients_traites):
        """
        Trouve le prochain patient non traité du jour

        Args:
            jour: Numéro du jour actuel
            patients_traites: Liste des IDs de patients déjà traités aujourd'hui

        Returns:
            Le prochain patient à consulter ou None s'il n'y en a plus
        """
        patients_du_jour = self.get_patients_for_day(jour)

        for patient in patients_du_jour:
            patient_id = patient.get("id")
            if patient_id not in patients_traites:
                return patient

        return None

    def count_patients_for_day(self, jour):
        """
        Compte combien de patients sont prévus pour un jour donné

        """
        return len(self.get_patients_for_day(jour))