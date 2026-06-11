// Global filter and stat card logic

function getFilteredData() {
    const dept = document.getElementById('filter-department').value;
    const loc = document.getElementById('filter-location').value;
    return teamData.filter(function(row) {
        if (dept && dept !== 'all' && row.department !== dept) return false;
        if (loc && loc !== 'all' && row.location !== loc) return false;
        return true;
    });
}

function updateStatCards(data) {
    // Headcount
    document.getElementById('stat-headcount').textContent = data.length;

    // Unique departments
    var depts = new Set(data.map(function(r) { return r.department; }));
    document.getElementById('stat-departments').textContent = depts.size;

    // Unique locations
    var locs = new Set(data.map(function(r) { return r.location; }));
    document.getElementById('stat-locations').textContent = locs.size;

    // Average tenure (1 decimal)
    var avgTenure = 0;
    if (data.length > 0) {
        var total = data.reduce(function(sum, r) { return sum + r.tenure_years; }, 0);
        avgTenure = (total / data.length).toFixed(1);
    }
    document.getElementById('stat-tenure').textContent = avgTenure + ' yrs';

    // Active vs On Leave — Probation grouped with Active
    var onLeave = data.filter(function(r) { return r.status === 'On Leave'; }).length;
    var active = data.length - onLeave;
    document.getElementById('stat-status').textContent = active + ' Active / ' + onLeave + ' On Leave';
}

function populateSelect(selectId, values) {
    var select = document.getElementById(selectId);
    // Keep the first "All" option, remove the rest
    while (select.options.length > 1) {
        select.remove(1);
    }
    values.forEach(function(val) {
        var option = document.createElement('option');
        option.value = val;
        option.textContent = val;
        select.appendChild(option);
    });
}

function populateFilterDropdowns(data) {
    var depts = [...new Set(data.map(function(r) { return r.department; }))].sort();
    var locs = [...new Set(data.map(function(r) { return r.location; }))].sort();
    populateSelect('filter-department', depts);
    populateSelect('filter-location', locs);
}

function applyFilters() {
    var filtered = getFilteredData();
    updateStatCards(filtered);
    // Phase 2 will add: rebuildAllCharts(filtered);
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', function() {
    populateFilterDropdowns(teamData);
    applyFilters();

    document.getElementById('filter-department').addEventListener('change', applyFilters);
    document.getElementById('filter-location').addEventListener('change', applyFilters);
});
