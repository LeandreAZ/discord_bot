-- Discord Bot - Database Schema
-- Author: RIBEIRO GONCALVES Léandre
-- License: MIT

CREATE DATABASE IF NOT EXISTS discord_bot;
USE discord_bot;

-- Table: alerts
CREATE TABLE IF NOT EXISTS alerts (
  alert_id INT AUTO_INCREMENT PRIMARY KEY,
  guild_id BIGINT,
  user_id BIGINT,
  date BIGINT,
  duration BIGINT
) ENGINE=InnoDB DEFAULT CHARSET=utf8 COLLATE=utf8_general_ci;

-- Table: bans
CREATE TABLE IF NOT EXISTS bans (
  guild_id BIGINT NOT NULL,
  user_id BIGINT NOT NULL,
  ban_date BIGINT,
  duration BIGINT,
  reason TEXT,
  PRIMARY KEY (guild_id, user_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8 COLLATE=utf8_general_ci;

-- Table: mutes
CREATE TABLE IF NOT EXISTS mutes (
  guild_id BIGINT NOT NULL,
  user_id BIGINT NOT NULL,
  mute_date BIGINT,
  duration BIGINT,
  reason TEXT,
  PRIMARY KEY (guild_id, user_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8 COLLATE=utf8_general_ci;

-- Table: scores
CREATE TABLE IF NOT EXISTS scores (
  score_id INT AUTO_INCREMENT PRIMARY KEY,
  guild_id BIGINT NOT NULL,
  user_id BIGINT NOT NULL,
  attempts INT NOT NULL,
  duration INT NOT NULL,
  board_type TINYINT NOT NULL DEFAULT 1,
  date_played TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT chk_board_type CHECK (board_type IN (1, 2, 3))
) ENGINE=InnoDB DEFAULT CHARSET=utf8 COLLATE=utf8_general_ci;