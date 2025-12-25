# This file is auto-generated from the current state of the database. Instead
# of editing this file, please use the migrations feature of Active Record to
# incrementally modify your database, and then regenerate this schema definition.
#
# This file is the source Rails uses to define your schema when running `bin/rails
# db:schema:load`. When creating a new database, `bin/rails db:schema:load` tends to
# be faster and is potentially less error prone than running all of your
# migrations from scratch. Old migrations may fail to apply correctly if those
# migrations use external dependencies or application code.
#
# It's strongly recommended that you check this file into your version control system.

ActiveRecord::Schema[8.0].define(version: 2025_12_25_182937) do
  create_table "campaigns", force: :cascade do |t|
    t.string "campaign_id"
    t.string "name"
    t.date "start_date"
    t.date "end_date"
    t.decimal "budget"
    t.string "target_demographic"
    t.datetime "created_at", null: false
    t.datetime "updated_at", null: false
    t.index ["campaign_id"], name: "index_campaigns_on_campaign_id", unique: true
  end

  create_table "exposures", force: :cascade do |t|
    t.string "user_id", null: false
    t.datetime "timestamp", null: false
    t.decimal "latitude", precision: 10, scale: 6, null: false
    t.decimal "longitude", precision: 10, scale: 6, null: false
    t.string "play_log_id", null: false
    t.string "campaign_id", null: false
    t.string "campaign_name", null: false
    t.string "unit_id"
    t.decimal "budget", precision: 12, scale: 2
    t.decimal "distance_meters", precision: 10, scale: 2
    t.string "device_type"
    t.datetime "created_at", null: false
    t.datetime "updated_at", null: false
    t.index ["campaign_name"], name: "index_exposures_on_campaign_name"
    t.index ["latitude", "longitude"], name: "index_exposures_on_location"
    t.index ["play_log_id"], name: "index_exposures_on_play_log_id"
    t.index ["timestamp"], name: "index_exposures_on_timestamp"
    t.index ["user_id"], name: "index_exposures_on_user_id"
  end

  create_table "movements", force: :cascade do |t|
    t.string "user_id"
    t.datetime "timestamp"
    t.decimal "latitude", precision: 10, scale: 6
    t.decimal "longitude", precision: 10, scale: 6
    t.string "device_type"
    t.datetime "created_at", null: false
    t.datetime "updated_at", null: false
    t.index ["timestamp"], name: "index_movements_on_timestamp"
    t.index ["user_id", "timestamp"], name: "index_movements_on_user_id_and_timestamp"
    t.index ["user_id"], name: "index_movements_on_user_id"
  end

  create_table "play_logs", force: :cascade do |t|
    t.string "play_log_id"
    t.string "unit_id"
    t.string "campaign_id"
    t.string "campaign_name"
    t.datetime "play_start_time"
    t.datetime "play_end_time"
    t.decimal "latitude", precision: 10, scale: 6
    t.decimal "longitude", precision: 10, scale: 6
    t.integer "radius_meters"
    t.decimal "budget"
    t.datetime "created_at", null: false
    t.datetime "updated_at", null: false
    t.index ["campaign_id"], name: "index_play_logs_on_campaign_id"
    t.index ["play_log_id"], name: "index_play_logs_on_play_log_id", unique: true
    t.index ["play_start_time"], name: "index_play_logs_on_play_start_time"
    t.index ["unit_id"], name: "index_play_logs_on_unit_id"
  end
end
