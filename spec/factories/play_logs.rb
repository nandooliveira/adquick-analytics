FactoryBot.define do
  factory :play_log do
    play_log_id { "MyString" }
    unit_id { "MyString" }
    campaign_id { "MyString" }
    campaign_name { "MyString" }
    play_start_time { "2025-12-25 14:12:20" }
    play_end_time { "2025-12-25 14:12:20" }
    latitude { "9.99" }
    longitude { "9.99" }
    radius_meters { 1 }
    budget { "9.99" }
  end
end
