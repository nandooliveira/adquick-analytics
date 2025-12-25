class CreateMovements < ActiveRecord::Migration[8.0]
  def change
    create_table :movements do |t|
      t.string :user_id
      t.datetime :timestamp
      t.decimal :latitude, precision: 10, scale: 6
      t.decimal :longitude, precision: 10, scale: 6
      t.string :device_type

      t.timestamps
    end
    add_index :movements, :user_id
    add_index :movements, :timestamp
    add_index :movements, [:user_id, :timestamp]
  end
end
