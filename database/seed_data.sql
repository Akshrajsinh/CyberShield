-- ============================================================
-- Seed data: Achievement / Badge catalogue
-- condition_type values understood by services/score_service.py:
--   missions_completed, perfect_missions, xp_total, fast_missions,
--   quiz_perfect_count, category_phishing, category_crypto, all_missions
-- ============================================================

INSERT OR IGNORE INTO achievements (code, name, description, icon, condition_type, condition_value) VALUES
('first_case',        'First Case Solved',      'Complete your very first investigation.',                 '🎯', 'missions_completed', 1),
('five_cases',        'Field Investigator',     'Complete 5 investigations.',                                '🕵️', 'missions_completed', 5),
('all_cases',         'Master Investigator',    'Complete all 15 missions in CyberShield.',                  '🏆', 'all_missions', 15),
('perfect_score',     'Perfect Investigation',  'Score 100% accuracy on any mission.',                       '⭐', 'perfect_missions', 1),
('perfect_x3',        'Sharp Eye',              'Score a perfect investigation 3 times.',                    '🔍', 'perfect_missions', 3),
('speed_demon',       'Speed Demon',            'Complete a mission in under 3 minutes.',                    '⚡', 'fast_missions', 1),
('quiz_master',       'Quiz Master',            'Answer 25 quiz questions correctly.',                       '🧠', 'quiz_correct_total', 25),
('phishing_expert',   'Phishing Expert',        'Complete the Phishing Email and Fake Job Offer missions.', '📧', 'category_phishing', 1),
('crypto_tracker',    'Crypto Tracker',         'Complete both cryptocurrency-related missions.',            '🪙', 'category_crypto', 1),
('xp_500',            'Rising Star',            'Earn a total of 500 XP.',                                   '✨', 'xp_total', 500),
('xp_2000',           'Cyber Legend',           'Earn a total of 2000 XP.',                                  '👑', 'xp_total', 2000),
('first_certificate', 'Certified',              'Earn your first mission certificate.',                      '📜', 'certificates_earned', 1);
