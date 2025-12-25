class CreatePlayLogs < ActiveRecord::Migration[8.0]
  def change
    create_table :play_logs do |t|
      t.string :play_log_id
      t.string :unit_id
      t.string :campaign_id
      t.string :campaign_name
      t.datetime :play_start_time
      t.datetime :play_end_time
      t.decimal :latitude, precision: 10, scale: 6
      t.decimal :longitude, precision: 10, scale: 6
      t.integer :radius_meters
      t.decimal :budget

      t.timestamps
    end
    add_index :play_logs, :play_log_id, unique: true
    add_index :play_logs, :campaign_id
    add_index :play_logs, :unit_id
    add_index :play_logs, :play_start_time
  end
end
