FactoryBot.define do
  factory :campaign do
    campaign_id { "MyString" }
    name { "MyString" }
    start_date { "2025-12-25" }
    end_date { "2025-12-25" }
    budget { "9.99" }
    target_demographic { "MyString" }
  end
end
