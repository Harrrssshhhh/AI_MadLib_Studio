document.addEventListener('DOMContentLoaded', () => {
    const poemForm = document.getElementById('poem-form');
    const submitBtn = document.getElementById('submit-btn');
    const poemDisplay = document.getElementById('poem-display');
    const copyBtn = document.getElementById('copy-btn');
    const toast = document.getElementById('toast');

    poemForm.addEventListener('submit', async (e) => {
        e.preventDefault();

        const keywords = document.getElementById('keywords').value;
        const mode = document.querySelector('input[name="mode"]:checked').value;
        
        if (!keywords.trim()) {
            showToast('Please enter some magic words!');
            return;
        }

        // Disable button and show spinner
        submitBtn.disabled = true;
        const originalBtnHtml = submitBtn.innerHTML;
        submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Making magic...';

        // Hide display and copy button
        poemDisplay.style.opacity = '0';
        copyBtn.style.display = 'none';

        try {
            const response = await fetch('/api/generate_poem', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ keywords, mode }),
            });

            const data = await response.json();

            if (response.ok) {
                // Success!
                poemDisplay.textContent = data.poem;
                poemDisplay.style.opacity = '1';
                copyBtn.style.display = 'inline-block';
            } else {
                // Error from server
                showToast(data.error || 'Oops! The magic failed.');
            }
        } catch (error) {
            console.error('Fetch error:', error);
            showToast('Something went wrong. Please try again later.');
        } finally {
            // Re-enable button
            submitBtn.disabled = false;
            submitBtn.innerHTML = originalBtnHtml;
        }
    });

    copyBtn.addEventListener('click', async () => {
        const poemText = poemDisplay.textContent;
        try {
            await navigator.clipboard.writeText(poemText);
            const originalBtnHtml = copyBtn.innerHTML;
            copyBtn.innerHTML = '<i class="fas fa-check"></i> Copied!';
            setTimeout(() => {
                copyBtn.innerHTML = originalBtnHtml;
            }, 2000);
        } catch (err) {
            console.error('Clipboard error:', err);
            showToast('Could not copy to clipboard.');
        }
    });

    function showToast(message) {
        toast.textContent = message;
        toast.style.display = 'block';
        setTimeout(() => {
            toast.style.display = 'none';
        }, 3000);
    }
});
