document.addEventListener('DOMContentLoaded', () => {
    const form = document.getElementById('prediction-form');
    const loader = document.getElementById('loader');
    const resultSection = document.getElementById('result-section');
    const resetBtn = document.getElementById('reset-btn');
    const editBtn = document.getElementById('edit-btn');
    const previewBtn = document.getElementById('preview-btn');

    // Modal elements
    const reportModal = document.getElementById('report-modal');
    const closeModalBtn = document.getElementById('close-modal-btn');
    const modalDownloadBtn = document.getElementById('modal-download-btn');

    // Report Data fields
    const reportData = {};
    // Result elements
    const riskPercentage = document.getElementById('risk-percentage');
    const progressMeter = document.getElementById('progress-meter');
    const riskBadge = document.getElementById('risk-badge');

    form.addEventListener('submit', async (e) => {
        e.preventDefault();

        // 1. Show loader, hide form
        form.parentElement.classList.add('hidden');
        loader.classList.remove('hidden');

        // 2. Gather data
        const formData = new FormData(form);
        const data = {
            Age: formData.get('age'),
            BMI: formData.get('bmi'),
            Age_of_Menarche: formData.get('age_menarche'),
            Pregnancies: formData.get('pregnancies'),
            Menopause: formData.get('menopause'),
            Family_History: formData.get('family_history'),
            Endometriosis: formData.get('endometriosis'),
            OC_Years: formData.get('oc_years'),
            Toxic_Exposure: formData.get('toxic_exposure'),
            CA125_Level: formData.get('ca125'),
            HE4_Level: formData.get('he4')
        };

        // Save form data for report later
        reportData.inputs = { ...data };

        try {
            // 3. Make API request
            const response = await fetch('http://localhost:5000/predict', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(data)
            });

            if (!response.ok) {
                throw new Error(`API error: ${response.status}`);
            }

            const result = await response.json();

            if (result.error) {
                throw new Error(result.error);
            }

            // 4. Update UI with results
            displayResults(result.risk_probability, result.risk_level);

        } catch (error) {
            console.error('Prediction failed:', error);
            alert('Failed to get prediction from server. Make sure the backend Flask app is running on port 5000.');

            // Revert UI on error
            loader.classList.add('hidden');
            form.parentElement.classList.remove('hidden');
        }
    });

    resetBtn.addEventListener('click', () => {
        // Reset the UI State
        resultSection.classList.add('hidden');
        form.reset();
        form.parentElement.classList.remove('hidden');

        // Reset progress bar
        progressMeter.style.strokeDashoffset = '283';
    });

    editBtn.addEventListener('click', () => {
        // Go back to the form without resetting values
        resultSection.classList.add('hidden');
        form.parentElement.classList.remove('hidden');

        // Reset progress bar to reset animation for next run
        progressMeter.style.strokeDashoffset = '283';
        window.scrollTo({ top: 0, behavior: 'smooth' });
    });

    previewBtn.addEventListener('click', () => {
        // Set Date
        document.getElementById('report-date').textContent = new Date().toLocaleDateString();

        // Populate Table inputs
        document.getElementById('td-age').textContent = reportData.inputs.Age;
        document.getElementById('td-bmi').textContent = reportData.inputs.BMI;
        document.getElementById('td-menopause').textContent = reportData.inputs.Menopause === "1" ? "Yes" : "No";
        document.getElementById('td-family').textContent = reportData.inputs.Family_History === "1" ? "Positive" : "Negative";
        document.getElementById('td-endometriosis').textContent = reportData.inputs.Endometriosis === "1" ? "Positive" : "Negative";
        document.getElementById('td-oc').textContent = reportData.inputs.OC_Years;
        document.getElementById('td-menarche').textContent = reportData.inputs.Age_of_Menarche;
        document.getElementById('td-pregnancies').textContent = reportData.inputs.Pregnancies;
        document.getElementById('td-toxic').textContent = reportData.inputs.Toxic_Exposure === "1" ? "High" : "Low";
        document.getElementById('td-ca125').textContent = reportData.inputs.CA125_Level;
        document.getElementById('td-he4').textContent = reportData.inputs.HE4_Level;

        // Populate Results
        const riskProbEl = document.getElementById('report-risk-prob');
        const riskLevelEl = document.getElementById('report-risk-level');

        riskProbEl.textContent = `${reportData.result.risk_probability}%`;
        riskLevelEl.textContent = reportData.result.risk_level;

        let color = '#000';
        if (reportData.result.risk_level.includes('High')) color = '#ff1744';
        else if (reportData.result.risk_level.includes('Moderate')) color = '#ff9100';
        else color = '#00e676';
        riskLevelEl.style.color = color;

        // Show Modal
        reportModal.classList.remove('hidden');
    });

    closeModalBtn.addEventListener('click', () => {
        reportModal.classList.add('hidden');
    });

    modalDownloadBtn.addEventListener('click', () => {
        const element = document.getElementById('report-print-area');

        // Temporarily style for PDF
        element.style.padding = '20px';

        const opt = {
            margin: 0.5,
            filename: 'OvaPredict_Analysis_Report.pdf',
            image: { type: 'jpeg', quality: 0.98 },
            html2canvas: { scale: 2, useCORS: true },
            jsPDF: { unit: 'in', format: 'letter', orientation: 'portrait' }
        };

        html2pdf().set(opt).from(element).save().then(() => {
            // Restore styling
            element.style.padding = '3rem';
        });
    });

    function displayResults(probability, level) {
        // Save result for report
        reportData.result = { risk_probability: probability, risk_level: level };

        // Hide loader, show results
        loader.classList.add('hidden');
        resultSection.classList.remove('hidden');

        // Update Text
        riskPercentage.textContent = `${probability}%`;
        riskBadge.textContent = level;

        // Animate circular progress bar
        // Total circumference is ~283 (2 * PI * 45)
        const circumference = 283;
        const offset = circumference - (probability / 100) * circumference;

        // Delay slighty for transition to trigger
        setTimeout(() => {
            progressMeter.style.strokeDashoffset = offset;
        }, 100);

        // Update colors based on risk
        let color, shadow;
        if (probability < 40) {
            color = 'var(--low-risk)';
            shadow = 'rgba(0, 230, 118, 0.3)';
        } else if (probability < 70) {
            color = 'var(--moderate-risk)';
            shadow = 'rgba(255, 145, 0, 0.3)';
        } else {
            color = 'var(--high-risk)';
            shadow = 'rgba(255, 23, 68, 0.3)';
        }

        progressMeter.style.stroke = color;
        riskBadge.style.backgroundColor = color;
        riskBadge.style.color = '#000';
        riskBadge.style.boxShadow = `0 4px 15px ${shadow}`;
    }
});
