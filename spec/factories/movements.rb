FactoryBot.define do
  factory :movement do
    user_id { "MyString" }
    timestamp { "2025-12-25 14:12:35" }
    latitude { "9.99" }
    longitude { "9.99" }
    device_type { "MyString" }
  end
end
