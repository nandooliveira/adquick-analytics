class DashboardController < ApplicationController
  layout 'dashboard'
  before_action :load_filters

  def index
    @exposures = apply_filters(Exposure.all)

    # Basic stats (use cached counts for performance)
    @total_exposures = @exposures.count
    @unique_users = @exposures.distinct.count(:user_id)
    @date_range = [@exposures.minimum(:timestamp), @exposures.maximum(:timestamp)]

    # Campaign stats
    @campaign_stats = @exposures.group(:campaign_name).count
    @campaign_efficiency = calculate_campaign_efficiency

    # Temporal data - optimized with raw SQL
    @hourly_data = calculate_hourly_data
    @daily_data = calculate_daily_data

    # Geographic data (sample for performance)
    @exposure_locations = @exposures.limit(1000).pluck(:latitude, :longitude, :campaign_name)
    @play_log_locations = load_play_log_locations

    # User insights - limit for performance using raw SQL
    sql = "SELECT COUNT(*) as count FROM exposures GROUP BY user_id LIMIT 1000"
    @exposures_per_user = ActiveRecord::Base.connection.execute(sql).map { |row| row['count'] }

    @top_users = @exposures.group(:user_id)
                           .select('user_id, COUNT(*) as count')
                           .order('count DESC')
                           .limit(10)
                           .map { |e| [e.user_id, e.count] }
                           .to_h

    # Device breakdown (if available)
    @device_breakdown = @exposures.where.not(device_type: nil).group(:device_type).count

    # Available campaigns for filter
    @campaigns = Exposure.distinct.pluck(:campaign_name).sort

    # Play log timeline
    @play_log_timeline = calculate_play_log_timeline
  end

  private

  def load_filters
    @selected_campaigns = params[:campaigns]&.reject(&:blank?) || []
    @start_date = params[:start_date].present? ? Date.parse(params[:start_date]) : nil
    @end_date = params[:end_date].present? ? Date.parse(params[:end_date]) : nil
  end

  def apply_filters(scope)
    scope = scope.where(campaign_name: @selected_campaigns) if @selected_campaigns.any?
    scope = scope.where('timestamp >= ?', @start_date) if @start_date
    scope = scope.where('timestamp <= ?', @end_date) if @end_date
    scope
  end

  def calculate_campaign_efficiency
    @exposures.group(:campaign_name)
              .select('campaign_name, COUNT(*) as exposure_count, MAX(budget) as budget')
              .map { |record| [record.campaign_name, (record.exposure_count.to_f / record.budget).round(2)] }
              .to_h
  end

  def calculate_hourly_data
    # Use raw SQL for performance - extract hour from timestamp
    sql = <<~SQL
      SELECT
        CAST(strftime('%H', timestamp) AS INTEGER) as hour,
        COUNT(*) as count
      FROM exposures
      #{build_where_clause}
      GROUP BY hour
      ORDER BY hour
    SQL

    results = ActiveRecord::Base.connection.execute(sql)
    results.each_with_object({}) { |row, hash| hash[row['hour']] = row['count'] }
  end

  def calculate_daily_data
    # Use raw SQL for performance - extract date from timestamp
    sql = <<~SQL
      SELECT
        DATE(timestamp) as date,
        COUNT(*) as count
      FROM exposures
      #{build_where_clause}
      GROUP BY date
      ORDER BY date
    SQL

    results = ActiveRecord::Base.connection.execute(sql)
    results.each_with_object({}) { |row, hash| hash[row['date']] = row['count'] }
  end

  def build_where_clause
    conditions = []
    conditions << "campaign_name IN (#{@selected_campaigns.map { |c| "'#{c}'" }.join(',')})" if @selected_campaigns.any?
    conditions << "timestamp >= '#{@start_date}'" if @start_date
    conditions << "timestamp <= '#{@end_date}'" if @end_date

    conditions.any? ? "WHERE #{conditions.join(' AND ')}" : ""
  end

  def load_play_log_locations
    play_logs = PlayLog.limit(1000) # Limit for performance
    play_logs = play_logs.where(campaign_name: @selected_campaigns) if @selected_campaigns.any?
    play_logs.pluck(:latitude, :longitude, :radius_meters, :campaign_name)
  end

  def calculate_play_log_timeline
    sql = <<~SQL
      SELECT
        DATE(play_start_time) as date,
        COUNT(*) as count
      FROM play_logs
      GROUP BY date
      ORDER BY date
      LIMIT 100
    SQL

    results = ActiveRecord::Base.connection.execute(sql)
    results.each_with_object({}) { |row, hash| hash[Date.parse(row['date'])] = row['count'] }
  end
end
