/**
 * GESTION DU SYSTÈME DE TRANSPORT MAURITANIE
 * Ce script gère l'interactivité, le calcul des prix et la génération dynamique.
 */

document.addEventListener('DOMContentLoaded', () => {

    // --- 1. NAVIGATION ENTRE LES SECTIONS ---
    const navItems = document.querySelectorAll('.nav-item');
    const sections = document.querySelectorAll('.page-section');

    navItems.forEach(item => {
        item.addEventListener('click', (e) => {
            e.preventDefault();
            const targetId = item.getAttribute('data-target');

            // Désactiver tous les onglets et masquer les sections
            navItems.forEach(nav => nav.classList.remove('active'));
            sections.forEach(sec => sec.classList.remove('active'));

            // Activer l'élément actuel
            item.classList.add('active');
            document.getElementById(targetId).classList.add('active');
        });
    });

    // --- 2. LOGIQUE DU CALCULATEUR ---
    const btnCalc = document.getElementById('btn-calc');
    if (btnCalc) {
        btnCalc.addEventListener('click', () => {
            const depart = document.getElementById('depart').value;
            const arrivee = document.getElementById('arrivee').value;
            
            // Empêcher le choix de deux villes identiques
            if (depart === arrivee) {
                alert("Erreur : Veuillez choisir deux villes différentes.");
                return;
            }

            // Mise à jour de l'affichage
            document.getElementById('res-depart').innerText = depart;
            document.getElementById('res-arrivee').innerText = arrivee;
            
            // Simulation d'un prix (en situation réelle, cela viendrait d'une base de données)
            const prixCalculé = Math.floor(Math.random() * (900 - 400) + 400);
            document.getElementById('res-price').innerText = prixCalculé;
            
            // Affichage du bloc résultat
            document.getElementById('calc-result').style.display = 'block';
        });
    }

    // --- 3. GÉNÉRATION DYNAMIQUE DES LIGNES ---
    const btnGen = document.getElementById('btn-generate-rows');
    const priceRows = document.getElementById('price-rows');
    const updateContainer = document.getElementById('update-container');
    const villesMauritanie = ["Nouakchott", "Nouadhibou", "Atar", "Rosso", "Zouérat", "Kiffa", "Néma"];

    if (btnGen) {
        btnGen.addEventListener('click', () => {
            const nbLignes = document.getElementById('nb-lignes').value;
            priceRows.innerHTML = ''; // Nettoyer le tableau avant génération

            for (let i = 1; i <= nbLignes; i++) {
                let optionsHtml = villesMauritanie.map(v => `<option value="${v}">${v}</option>`).join('');
                
                priceRows.innerHTML += `
                    <tr>
                        <td><strong>#${i}</strong></td>
                        <td><select>${optionsHtml}</select></td>
                        <td><select>${optionsHtml}</select></td>
                        <td><input type="number" placeholder="Ex: 500"></td>
                    </tr>
                `;
            }
            updateContainer.style.display = 'block';
        });
    }

    // --- 4. SIMULATION DE SAUVEGARDE (BARRE DE CHARGEMENT) ---
    const btnSave = document.getElementById('btn-save-prices');
    if (btnSave) {
        btnSave.addEventListener('click', () => {
            btnSave.disabled = true;
            document.getElementById('sync-progress').style.display = 'block';
            document.getElementById('final-msg').style.display = 'none';
            
            let bar = document.getElementById('p-bar');
            let progression = 0;
            
            // Animation de la progression
            let interval = setInterval(() => {
                progression += 5;
                bar.style.width = progression + '%';
                
                if (progression >= 100) {
                    clearInterval(interval);
                    document.getElementById('sync-progress').style.display = 'none';
                    document.getElementById('final-msg').style.display = 'block';
                    btnSave.disabled = false;
                    bar.style.width = '0%'; // Réinitialiser pour la prochaine fois
                }
            }, 100);
        });
    }
});