const API_URL = "https://nrqnc8iit8.execute-api.ap-south-1.amazonaws.com/Prod";

document.addEventListener('DOMContentLoaded', () => {
    const toggle = document.getElementById('system-toggle');
    const statusText = document.getElementById('status-text');

    // Fetch Data from API
    async function fetchData() {
        try {
            const response = await fetch(`${API_URL}/stats`);
            const data = await response.json();

            document.getElementById('leads-count').innerText = data.leads_transferred;
            document.getElementById('success-rate').innerText = data.success_rate + "%";
            document.getElementById('failure-rate').innerText = data.failure_rate + "%";

            isSystemOn = data.system_status;
            updateUI(isSystemOn);
        } catch (error) {
            console.error('Error fetching stats:', error);
            statusText.innerText = "Error connecting to system";
            statusText.style.color = "orange";
        }
    }

    fetchData();

    toggle.addEventListener('change', async (e) => {
        const newState = e.target.checked ? 'ON' : 'OFF';
        // Optimistic UI update
        updateUI(e.target.checked);

        try {
            await fetch(`${API_URL}/config`, {
                method: 'POST',
                body: JSON.stringify({ status: newState })
            });
            console.log(`System switched ${newState}`);
        } catch (error) {
            console.error('Error updating config:', error);
            // Revert on error
            updateUI(!e.target.checked);
            alert("Failed to update system status");
        }
    });

    function updateUI(isOn) {
        toggle.checked = isOn;
        statusText.innerText = `System is ${isOn ? 'ON' : 'OFF'}`;
        statusText.style.color = isOn ? '#27ae60' : '#c0392b';
    }
});
