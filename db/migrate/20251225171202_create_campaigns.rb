class CreateCampaigns < ActiveRecord::Migration[8.0]
  def change
    create_table :campaigns do |t|
      t.string :campaign_id
      t.string :name
      t.date :start_date
      t.date :end_date
      t.decimal :budget
      t.string :target_demographic

      t.timestamps
    end
    add_index :campaigns, :campaign_id, unique: true
  end
end
