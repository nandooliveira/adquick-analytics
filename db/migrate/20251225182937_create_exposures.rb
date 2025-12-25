class CreateExposures < ActiveRecord::Migration[8.0]
  def change
    create_table :exposures do |t|
      t.string :user_id, null: false
      t.datetime :timestamp, null: false
      t.decimal :latitude, precision: 10, scale: 6, null: false
      t.decimal :longitude, precision: 10, scale: 6, null: false
      t.string :play_log_id, null: false
      t.string :campaign_id, null: false
      t.string :campaign_name, null: false
      t.string :unit_id
      t.decimal :budget, precision: 12, scale: 2
      t.decimal :distance_meters, precision: 10, scale: 2
      t.string :device_type

      t.timestamps
    end

    # Indexes for dashboard queries
    add_index :exposures, :campaign_name
    add_index :exposures, :user_id
    add_index :exposures, :timestamp
    add_index :exposures, [:latitude, :longitude], name: 'index_exposures_on_location'
    add_index :exposures, :play_log_id
  end
end
