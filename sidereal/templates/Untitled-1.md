{% extends "base.html" %}

{% block title %}My Profile{% endblock %}

{% block content %}
<div class="container">
    <div class="profile-page">
        <div class="page-header">
            <h1>My Profile</h1>
        </div>

        <div class="profile-content">
            <div class="profile-sidebar">
                <div class="profile-card">
                    <div class="profile-avatar">
                        {% if current_user.avatar %}
                            <img src="{{ current_user.avatar }}" alt="Profile picture">
                        {% else %}
                            <div class="avatar-placeholder">
                                {{ current_user.username[0].upper() }}
                            </div>
                        {% endif %}
                    </div>
                    <div class="profile-info">
                        <h2>{{ current_user.username }}</h2>
                        <p class="profile-email">{{ current_user.email }}</p>
                        <p class="profile-joined">Joined: {{ current_user.created_at.strftime('%B %d, %Y') }}</p>
                    </div>
                    <div class="profile-actions">
                        <a href="{{ url_for('profile.edit_profile') }}" class="btn btn-secondary">Edit Profile</a>
                    </div>
                </div>

                <div class="profile-stats">
                    <div class="stat-item">
                        <div class="stat-value">{{ saved_items|length }}</div>
                        <div class="stat-label">Saved Items</div>
                    </div>
                    <div class="stat-item">
                        <div class="stat-value">{{ liked_items|length }}</div>
                        <div class="stat-label">Liked Items</div>
                    </div>
                </div>
            </div>

            <div class="profile-main">
                <div class="profile-section">
                    <h3>Your Preferences</h3>
                    <div class="preferences-list">
                        {% if current_user.preferences %}
                            <div class="preference-item">
                                <strong>Role:</strong> {{ current_user.role or "Not specified" }}
                            </div>
                            <div class="preference-item">
                                <strong>Interests:</strong> 
                                {% if current_user.interests %}
                                    {% for interest in current_user.interests.split(',') %}
                                        <span class="tag">{{ interest.strip() }}</span>
                                    {% endfor %}
                                {% else %}
                                    <span class="text-muted">No interests specified</span>
                                {% endif %}
                            </div>
                        {% else %}
                            <p class="no-preferences">
                                You haven't set any preferences yet. 
                                <a href="{{ url_for('profile.edit_preferences') }}">Set your preferences</a> to get better recommendations.
                            </p>
                        {% endif %}
                    </div>
                </div>

                <div class="profile-section">
                    <div class="section-header">
                        <h3>Saved Items</h3>
                        {% if saved_items %}
                            <a href="{{ url_for('profile.saved_items') }}" class="view-all">View All</a>
                        {% endif %}
                    </div>
                    {% if saved_items %}
                        <div class="items-grid">
                            {% for item in saved_items[:3] %}
                                <div class="item-card">
                                    <h4>{{ item.title }}</h4>
                                    <p class="item-category">{{ item.category }}</p>
                                    <div class="item-actions">
                                        <a href="{{ url_for('item.item_detail', item_id=item.id) }}" class="btn btn-sm btn-outline">View</a>
                                    </div>
                                </div>
                            {% endfor %}
                        </div>
                    {% else %}
                        <p class="no-items">You haven't saved any items yet.</p>
                    {% endif %}
                </div>

                <div class="profile-section">
                    <div class="section-header">
                        <h3>Recent Activity</h3>
                    </div>
                    {% if recent_activity %}
                        <div class="activity-timeline">
                            {% for activity in recent_activity %}
                                <div class="activity-item">
                                    <div class="activity-icon">
                                        {% if activity.type == 'like' %}
                                            <i class="fas fa-heart"></i>
                                        {% elif activity.type == 'save' %}
                                            <i class="fas fa-bookmark"></i>
                                        {% elif activity.type == 'view' %}
                                            <i class="fas fa-eye"></i>
                                        {% endif %}
                                    </div>
                                    <div class="activity-content">
                                        <div class="activity-text">
                                            You {{ activity.type }}d 
                                            <a href="{{ url_for('item.item_detail', item_id=activity.item.id) }}">{{ activity.item.title }}</a>
                                        </div>
                                        <div class="activity-time">
                                            {{ activity.timestamp.strftime('%B %d, %Y at %H:%M') }}
                                        </div>
                                    </div>
                                </div>
                            {% endfor %}
                        </div>
                    {% else %}
                        <p class="no-activity">No recent activity.</p>
                    {% endif %}
                </div>
            </div>
        </div>
    </div>
</div>
{% endblock %}