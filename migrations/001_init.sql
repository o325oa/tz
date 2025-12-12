-- Таблица видео (итоговая статистика)
CREATE TABLE videos (
    id BIGSERIAL PRIMARY KEY,
    creator_id BIGINT NOT NULL,
    video_created_at TIMESTAMP WITH TIME ZONE NOT NULL,
    views_count BIGINT NOT NULL DEFAULT 0,
    likes_count BIGINT NOT NULL DEFAULT 0,
    comments_count BIGINT NOT NULL DEFAULT 0,
    reports_count BIGINT NOT NULL DEFAULT 0,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Таблица снапшотов (почасовая статистика)
CREATE TABLE video_snapshots (
    id BIGSERIAL PRIMARY KEY,
    video_id BIGINT NOT NULL REFERENCES videos(id) ON DELETE CASCADE,
    views_count BIGINT NOT NULL DEFAULT 0,
    likes_count BIGINT NOT NULL DEFAULT 0,
    comments_count BIGINT NOT NULL DEFAULT 0,
    reports_count BIGINT NOT NULL DEFAULT 0,
    delta_views_count BIGINT NOT NULL DEFAULT 0,
    delta_likes_count BIGINT NOT NULL DEFAULT 0,
    delta_comments_count BIGINT NOT NULL DEFAULT 0,
    delta_reports_count BIGINT NOT NULL DEFAULT 0,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Индексы для быстрых запросов
CREATE INDEX idx_videos_creator_date ON videos(creator_id, video_created_at);
CREATE INDEX idx_videos_views ON videos(views_count);
CREATE INDEX idx_snapshots_video_date ON video_snapshots(video_id, created_at);
CREATE INDEX idx_snapshots_date_delta ON video_snapshots(created_at) WHERE delta_views_count > 0;
CREATE INDEX idx_snapshots_date ON video_snapshots(created_at);
