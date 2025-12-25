# == Schema Information
#
# Table name: exposures
#
#  id               :integer          not null, primary key
#  user_id          :string           not null
#  timestamp        :datetime         not null
#  latitude         :decimal(10, 6)   not null
#  longitude        :decimal(10, 6)   not null
#  play_log_id      :string           not null
#  campaign_id      :string           not null
#  campaign_name    :string           not null
#  unit_id          :string
#  budget           :decimal(12, 2)
#  distance_meters  :decimal(10, 2)
#  device_type      :string
#  created_at       :datetime         not null
#  updated_at       :datetime         not null
#

class Exposure < ApplicationRecord
  # Validations
  validates :user_id, presence: true
  validates :timestamp, presence: true
  validates :latitude, presence: true
  validates :longitude, presence: true
  validates :play_log_id, presence: true
  validates :campaign_id, presence: true
  validates :campaign_name, presence: true

  # Scopes for dashboard queries
  scope :by_campaign, ->(campaign_name) { where(campaign_name: campaign_name) }
  scope :by_user, ->(user_id) { where(user_id: user_id) }
  scope :in_date_range, ->(start_date, end_date) { where(timestamp: start_date..end_date) }
  scope :recent, -> { order(timestamp: :desc) }

  # Dashboard analytics methods
  def self.total_exposures
    count
  end

  def self.unique_users
    distinct.count(:user_id)
  end

  def self.campaign_stats
    group(:campaign_name).select(
      'campaign_name',
      'COUNT(*) as total_exposures',
      'COUNT(DISTINCT user_id) as unique_users',
      'AVG(distance_meters) as avg_distance',
      'MIN(budget) as budget'
    )
  end

  def self.hourly_distribution
    group("strftime('%H', timestamp)").count
  end

  def self.daily_distribution
    group("strftime('%w', timestamp)").count
  end

  def self.geographic_hotspots(top_n = 10)
    select('ROUND(latitude, 3) as lat, ROUND(longitude, 3) as lng, COUNT(*) as exposure_count')
      .group('lat, lng')
      .order('exposure_count DESC')
      .limit(top_n)
  end

  def self.reach_and_frequency
    {
      total_reach: distinct.count(:user_id),
      total_exposures: count,
      avg_frequency: count.to_f / distinct.count(:user_id)
    }
  end
end
