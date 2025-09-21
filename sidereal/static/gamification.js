/**
 * Gamification functionality for SIDEREAL
 */

// Store for active notifications
const activeNotifications = [];

/**
 * Show a gamification notification
 * @param {string} type - Type of notification: 'achievement', 'points', or 'level-up'
 * @param {string} title - Title text
 * @param {string} message - Message text
 * @param {string} icon - FontAwesome icon class
 */
function showGamificationNotification(type, title, message, icon = 'fas fa-trophy') {
    // Create notification element
    const notification = document.createElement('div');
    notification.className = `gamification-notification ${type}`;
    notification.id = `notification-${Date.now()}`;
    
    // Add notification content
    notification.innerHTML = `
        <button class="gamification-notification-close">&times;</button>
        <div class="gamification-notification-header">
            <div class="gamification-notification-icon ${type}">
                <i class="${icon}"></i>
            </div>
            <h3 class="gamification-notification-title">${title}</h3>
        </div>
        <div class="gamification-notification-body">
            ${message}
        </div>
        <div class="gamification-notification-footer">
            <a href="/gamification/profile">View all achievements</a>
        </div>
    `;
    
    // Add to DOM
    document.body.appendChild(notification);
    
    // Add to active notifications
    activeNotifications.push(notification);
    
    // Position vertically if multiple notifications
    if (activeNotifications.length > 1) {
        let offset = 0;
        for (let i = 0; i < activeNotifications.length - 1; i++) {
            if (document.body.contains(activeNotifications[i])) {
                offset += activeNotifications[i].offsetHeight + 10;
            }
        }
        notification.style.bottom = `${20 + offset}px`;
    }
    
    // Add close button event
    const closeBtn = notification.querySelector('.gamification-notification-close');
    closeBtn.addEventListener('click', () => {
        closeNotification(notification);
    });
    
    // Auto-close after 5 seconds
    setTimeout(() => {
        closeNotification(notification);
    }, 5000);
}

/**
 * Close a notification
 * @param {HTMLElement} notification - The notification element to close
 */
function closeNotification(notification) {
    notification.style.animation = 'slideOut 0.3s ease-in forwards';
    setTimeout(() => {
        if (document.body.contains(notification)) {
            document.body.removeChild(notification);
            
            // Remove from active notifications
            const index = activeNotifications.indexOf(notification);
            if (index > -1) {
                activeNotifications.splice(index, 1);
            }
            
            // Reposition remaining notifications
            repositionNotifications();
        }
    }, 300);
}

/**
 * Reposition active notifications
 */
function repositionNotifications() {
    let offset = 0;
    for (let i = 0; i < activeNotifications.length; i++) {
        if (document.body.contains(activeNotifications[i])) {
            activeNotifications[i].style.bottom = `${20 + offset}px`;
            offset += activeNotifications[i].offsetHeight + 10;
        }
    }
}

/**
 * Handle gamification data from API responses
 * @param {Object} data - Response data containing gamification information
 */
function handleGamificationResponse(data) {
    if (data.new_achievements && data.new_achievements.length > 0) {
        data.new_achievements.forEach(achievement => {
            showGamificationNotification(
                'achievement',
                'Achievement Unlocked!',
                `You've earned the "${achievement}" achievement.`,
                'fas fa-medal'
            );
        });
    }
    
    if (data.level_up) {
        showGamificationNotification(
            'level-up',
            'Level Up!',
            `Congratulations! You've reached level ${data.new_level}.`,
            'fas fa-arrow-up'
        );
    }
    
    if (data.points_awarded) {
        showGamificationNotification(
            'points',
            'Points Earned',
            `You've earned ${data.points_awarded} points.`,
            'fas fa-plus-circle'
        );
    }
}

/**
 * Update gamification info in the header
 * @param {number} level - User's current level
 * @param {number} points - User's current points
 */
function updateUserLevelInfo(level, points) {
    const levelIndicator = document.querySelector('.user-level-badge');
    const pointsIndicator = document.querySelector('.user-points');
    
    if (levelIndicator) {
        levelIndicator.textContent = level;
    }
    
    if (pointsIndicator) {
        pointsIndicator.textContent = `${points} pts`;
    }
}

// Export functions for use in other scripts
window.GamificationSystem = {
    showNotification: showGamificationNotification,
    handleResponse: handleGamificationResponse,
    updateUserLevel: updateUserLevelInfo
};
