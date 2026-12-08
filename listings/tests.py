from django.test import TestCase
from django.contrib.auth import get_user_model, SESSION_KEY
from .models import PropertyType, Neighborhood, PropertyStatus, Property, Profile
from django.core.files.uploadedfile import SimpleUploadedFile
from datetime import date


# Create your tests here.
class AdminLoginTests(TestCase):
    def setUp(self):
        User = get_user_model()

        #Creating a staff member
        self.staff_user = User.objects.create_user(
            username="staff_member",
            email="staff@example.com",
            password="password123",
            is_staff=True
        )


    def test_login_pass(self):
        # Correct username/password
        response = self.client.post("/listings/login/", {"username": "staff_member", "password": "password123"})
        # Check for the correct redirect
        self.assertRedirects(response, "/listings/")


    def test_login_wrong_pass_fail(self):
        # Intentionally wrong password
        response = self.client.post("/listings/login/", {"username": "staff_member", "password": "password"})
        # Check for incorrect user/pass popup
        self.assertContains(response, "Invalid username or password.")


    def test_real_username(self):
        # Intentionally wrong username
        response = self.client.post("/listings/login/", {"username": "staff_member1", "password": "password123"})
        # Check for incorrect user/pass popup
        self.assertContains(response, "Invalid username or password.")


    def test_empty_username(self):
        # Input only a password
        response = self.client.post("/listings/login/", {"password": "password123"})
        form = response.context["form"]
        # Check for "This field is required on username"
        self.assertFormError(form, "username", "This field is required.")


    def test_empty_password(self):
        # Input only a username
        response = self.client.post("/listings/login/", {"username": "staff_member"})
        form = response.context["form"]
        # Check for "This field is required on password"
        self.assertFormError(form, "password", "This field is required.")



class AdminLogoutTests(TestCase): 

    def setUp(self):
        User = get_user_model()

        #Creating a staff member
        self.staff_user = User.objects.create_user(
            username="staff_member",
            email="staff@example.com",
            password="password123",
            is_staff=True
        )


    def test_logout(self):
        # Login
        self.client.force_login(self.staff_user)
        # Making sure the test user is logged in
        self.assertIn(SESSION_KEY, self.client.session)

        # Logout
        self.client.post("/listings/logout/")
        # Checking to see logout successful
        self.assertNotIn(SESSION_KEY, self.client.session)


    def test_logged_out_loses_access(self): ############### CHECK THIS ONE #################
        # Login
        self.client.force_login(self.staff_user)
        # Making sure the test user is logged in
        self.assertIn(SESSION_KEY, self.client.session)

        # Logout
        self.client.post("/listings/logout/")
        # Checking to see logout successful
        self.assertNotIn(SESSION_KEY, self.client.session)

        # Making sure visitor has no access to admin pages
        response = self.client.post("/listings/manage/")
        # Should take you to an admin login page
        self.assertRedirects(response, "/admin/login/?next=/listings/manage/")
        

    def test_logout_when_not_logged_in(self):
        # No Login
        # Try to logout
        response = self.client.post("/listings/logout/")
        # Check for error
        self.assertRedirects(response, "/listings/")
                

    def test_cant_log_out_with_GET(self):
        # Login
        self.client.force_login(self.staff_user)
        # Making sure the test user is logged in
        self.assertIn(SESSION_KEY, self.client.session)

        # Try to logout using a GET
        response = self.client.get("/listings/logout/")
        self.assertEqual(response.status_code, 405)

        # Make sure user is still logged in
        self.assertIn(SESSION_KEY, self.client.session)


    def test_logout_redirects(self):
        # Login
        self.client.force_login(self.staff_user)
        # Making sure the test user is logged in
        self.assertIn(SESSION_KEY, self.client.session)

        # Navigate to a different page
        self.client.get("/listings/manage/")

        # Logout
        response = self.client.post("/listings/logout/")
        # Making sure user is logged out
        self.assertNotIn(SESSION_KEY, self.client.session)
        # Checking user got redirected to landing page
        self.assertRedirects(response, "/listings/")



class addListingTest(TestCase):

    def setUp(self):
        User = get_user_model()
        
        #Creating a staff member
        self.staff_user = User.objects.create_user(
            username="staff_member",
            email="staff@example.com",
            password="password123",
            is_staff=True
        )

        # Fake images
        self.photo1 = SimpleUploadedFile("photo1.jpg", b"fake image data", content_type="image/jpeg")
        self.photo2 = SimpleUploadedFile("photo2.jpg", b"fake image data", content_type="image/jpeg")
        self.photo3 = SimpleUploadedFile("photo3.jpg", b"fake image data", content_type="image/jpeg")
        self.photo4 = SimpleUploadedFile("photo4.jpg", b"fake image data", content_type="image/jpeg")
        self.photo5 = SimpleUploadedFile("photo5.jpg", b"fake image data", content_type="image/jpeg")
        self.photo6 = SimpleUploadedFile("photo6.jpg", b"fake image data", content_type="image/jpeg")
        self.photo7 = SimpleUploadedFile("photo7.jpg", b"fake image data", content_type="image/jpeg")
        self.photo8 = SimpleUploadedFile("photo8.jpg", b"fake image data", content_type="image/jpeg")
        self.photo9 = SimpleUploadedFile("photo9.jpg", b"fake image data", content_type="image/jpeg")
        self.photo10 = SimpleUploadedFile("photo10.jpg", b"fake image data", content_type="image/jpeg")
        self.photo11 = SimpleUploadedFile("photo11.jpg", b"fake image data", content_type="image/jpeg")

        # Combine into a group
        self.photos = [self.photo1, self.photo2, self.photo3, self.photo4,
                       self.photo5, self.photo6, self.photo7, self.photo8,
                       self.photo9, self.photo10, self.photo11]

        # Bad fakes ------ Claude helped with making the file larger ------ 
        self.too_big = SimpleUploadedFile("large1.jpg", b"x" * (5 * 1024 * 1024 + 1), content_type="image/jpeg")
        self.wrong_type = SimpleUploadedFile("photo.pdf", b"fake image data", content_type="application/pdf")

        # Bad fake groups
        self.group_with_wrong_type = [self.photo1, self.photo2, self.photo3, self.wrong_type]
        self.group_with_too_large = [self.photo1, self.photo2, self.photo3, self.too_big]

        # Build one listing with valid data - copy in each test removing one piece
        self.property_type = PropertyType.objects.create(property_type_name="Tudor")
        self.neighborhood = Neighborhood.objects.create(neighborhood_name="Downtown")
        self.property_status = PropertyStatus.objects.create(property_status_name="Available")
        
        # Build with Valid Data
        self.valid_data = {"property_address": "123 abc Lane", 
                           "property_price": "150000", 
                            "property_type": self.property_type.pk, 
                            "neighborhood": self.neighborhood.pk,
                            "property_status": self.property_status.pk,
                            "property_description": "ABCD",
                            "property_bedrooms": "1",
                            "property_bathrooms": "2",
                            "property_garage_spaces": "2",
                            "property_listed_date": "2026-12-11",
                            "photos": self.photos[:4]
                            }

    def test_valid_listing(self):
        # Login
        self.client.force_login(self.staff_user)
        # Check for actual listing created
        response = self.client.post("/listings/add/", self.valid_data, follow=True)
        # Check for redirect before looking for the listing address
        self.assertContains(response, "123 abc Lane")

    # Double check with team on this one ---- Not done
    def test_invalid_price(self):
        # Check for 50,000 increment of price
        pass


    def test_price_too_high(self):         
        # Login
        self.client.force_login(self.staff_user)

        # Copy valid listing, change price to 12 digits
        too_many_digits = self.valid_data.copy()
        too_many_digits["property_price"] = "111111111111"
        # Check for input over max digits
        response = self.client.post("/listings/add/", too_many_digits, follow=True)
        form = response.context["form"]

        # Check for popup saying "Ensure that there are no more than 12 digits in total."
        self.assertFormError(form, "property_price", "Ensure that there are no more than 10 digits before the decimal point.")


    def test_incorrect_property_type(self):     
        # Login
        self.client.force_login(self.staff_user)

        # Copy valid listing, change property type to something not in list
        invalid_property_type = self.valid_data.copy()
        invalid_property_type["property_type"] = "House"
        # Check for entry of incorrect property type
        response = self.client.post("/listings/add/", invalid_property_type, follow=True)
        form = response.context["form"]

        # Check for popup saying "Select a valid choice. That choice is not one of the available choices."
        self.assertFormError(form, "property_type", "Select a valid choice. That choice is not one of the available choices.")


    def test_missing_neighborhood(self):        
        # Login
        self.client.force_login(self.staff_user)

        # Copy valid listing, change neighborhood to something not in list
        invalid_neighborhood = self.valid_data.copy()
        invalid_neighborhood["neighborhood"] = "Orange County"
        # Check for incorrect neighborhood
        response = self.client.post("/listings/add/", invalid_neighborhood, follow=True)
        form = response.context["form"]

        # Check for popup saying "Select a valid choice. That choice is not one of the available choices."
        self.assertFormError(form, "neighborhood", "Select a valid choice. That choice is not one of the available choices.")
        

    def test_address_check(self):        
        # Login
        self.client.force_login(self.staff_user)

        # Copy valid listing, remove address entry
        empty_address = self.valid_data.copy()
        empty_address["property_address"] = ""
        # Check for missing address
        response = self.client.post("/listings/add/", empty_address, follow=True)
        form = response.context["form"]

        # Check for popup saying "This field is required."
        self.assertFormError(form, "property_address", "This field is required.")
      

    def test_missing_price(self):        
        # Login
        self.client.force_login(self.staff_user)

        # Copy valid listing, remove price
        empty_price = self.valid_data.copy()
        empty_price["property_price"] = ""

        response = self.client.post("/listings/add/", empty_price, follow=True)
        form = response.context["form"]

        # Check for popup saying "This field is required."
        self.assertFormError(form, "property_price", "This field is required.")


    def test_description_check(self):        
        # Login
        self.client.force_login(self.staff_user)

        # Copy valid listing, remove description
        empty_description = self.valid_data.copy()
        empty_description["property_description"] = ""

        response = self.client.post("/listings/add/", empty_description, follow=True)
        form = response.context["form"]

        # Check for popup saying "This field is required."
        self.assertFormError(form, "property_description", "This field is required.")

    
    def test_empty_bedrooms_check(self):        
        # Login
        self.client.force_login(self.staff_user)

        # Copy valid listing, remove bedrooms
        empty_bedrooms = self.valid_data.copy()
        empty_bedrooms["property_bedrooms"] = ""

        response = self.client.post("/listings/add/", empty_bedrooms, follow=True)
        form = response.context["form"]

        # Check for popup saying "This field is required."
        self.assertFormError(form, "property_bedrooms", "This field is required.")

    
    def test_invalid_bedrooms_check(self):        
        # Login
        self.client.force_login(self.staff_user)

        # Copy valid listing, remove bedrooms
        empty_bedrooms = self.valid_data.copy()
        empty_bedrooms["property_bedrooms"] = ".01"

        response = self.client.post("/listings/add/", empty_bedrooms, follow=True)
        form = response.context["form"]

        # Check for popup saying "Enter a whole number."
        self.assertFormError(form, "property_bedrooms", "Enter a whole number.")


    def test_empty_bathroom_check(self):        
        # Login
        self.client.force_login(self.staff_user)

        # Copy valid listing, remove bathrooms
        empty_bathroom = self.valid_data.copy()
        empty_bathroom["property_bathrooms"] = ""

        response = self.client.post("/listings/add/", empty_bathroom, follow=True)
        form = response.context["form"]

        # Check for popup saying "This field is required."
        self.assertFormError(form, "property_bathrooms", "This field is required.")


    def test_invalid_bathroom_check(self):        
        # Login
        self.client.force_login(self.staff_user)

        # Copy valid listing, remove bathrooms
        invalid_bathroom = self.valid_data.copy()
        invalid_bathroom["property_bathrooms"] = "2.21"

        response = self.client.post("/listings/add/", invalid_bathroom, follow=True)
        form = response.context["form"]

        # Check for popup saying "Ensure that there are no more than 1 decimal place."
        self.assertFormError(form, "property_bathrooms", "Ensure that there are no more than 1 decimal place.")


    def test_empty_garage_check(self):        
        # Login
        self.client.force_login(self.staff_user)

        # Copy valid listing, remove garage spaces
        empty_garage = self.valid_data.copy()
        empty_garage["property_garage_spaces"] = ""

        response = self.client.post("/listings/add/", empty_garage, follow=True)
        form = response.context["form"]

        # Check for popup saying "This field is required."
        self.assertFormError(form, "property_garage_spaces", "This field is required.")


    def test_invalid_garage_check(self):        
        # Login
        self.client.force_login(self.staff_user)

        # Copy valid listing, remove garage spaces
        invalid_garage = self.valid_data.copy()
        invalid_garage["property_garage_spaces"] = ".1"

        response = self.client.post("/listings/add/", invalid_garage, follow=True)
        form = response.context["form"]

        # Check for popup saying "Enter a whole number."
        self.assertFormError(form, "property_garage_spaces", "Enter a whole number.")


    def test_listed_date_check(self):        
        # Login
        self.client.force_login(self.staff_user)

        # Copy valid listing, remove listed date
        empty_date = self.valid_data.copy()
        empty_date["property_listed_date"] = ""

        response = self.client.post("/listings/add/", empty_date, follow=True)
        form = response.context["form"]

        # Check for popup saying "This field is required."
        self.assertFormError(form, "property_listed_date", "This field is required.")


    # ------ Is this where we want a user without privileges to navigate to if they try manually typing in the address? ------
    def test_add_listing_not_logged_in(self):
        # Make sure a regular visitor can't add a listing
        # Check for actual listing created
        response = self.client.post("/listings/add/", self.valid_data, follow=True)
        # Check for redirect before looking for the listing address
        self.assertRedirects(response, "/admin/login/?next=/listings/add/")


    def test_three_pics(self):        
        # Login
        self.client.force_login(self.staff_user)

        # Copy valid listing, remove price
        not_enough_pics = self.valid_data.copy()
        not_enough_pics["photos"] = self.photos[:3]

        response = self.client.post("/listings/add/", not_enough_pics, follow=True)

        # Check for popup saying "Please upload at least 4 photos"
        self.assertContains(response, "Please upload at least 4 photos")


    def test_eleven_pics(self):        
        # Login
        self.client.force_login(self.staff_user)

        # Copy valid listing, remove price
        not_enough_pics = self.valid_data.copy()
        not_enough_pics["photos"] = self.photos[:11]

        response = self.client.post("/listings/add/", not_enough_pics, follow=True)

        # Check for popup saying "You can upload a maximum of 10 photos."
        self.assertContains(response, "You can upload a maximum of 10 photos.")


    def test_incorrect_photo_extension(self):         
        # Login
        self.client.force_login(self.staff_user)

        # Copy valid listing, remove price
        wrong_file = self.valid_data.copy()
        wrong_file["photos"] = self.group_with_wrong_type
        # Try uploading a file that is incompatible
        response = self.client.post("/listings/add/", wrong_file, follow=True)

        # Check for popup saying "Only JPEG, PNG, and WebP images are allowed."
        self.assertContains(response, "Only JPEG, PNG, and WebP images are allowed.")


    def test_pics_size_limit(self):        
        # Login
        self.client.force_login(self.staff_user)

        # Copy valid listing, remove price
        too_big = self.valid_data.copy()
        too_big["photos"] = self.group_with_too_large

        response = self.client.post("/listings/add/", too_big, follow=True)

        # Check for popup saying "Each photo must be 5 MB or smaller."
        self.assertContains(response, "Each photo must be 5 MB or smaller.")



class ListingStatusTests(TestCase):

    def setUp(self):
        User = get_user_model()
        
        #Creating a staff member
        self.staff_user = User.objects.create_user(
            username="staff_member",
            email="staff@example.com",
            password="password123",
            is_staff=True
        )

        #Creating a regular user
        self.user = User.objects.create_user(
            username="tyler",
            email="tyler@example.com",
            password="password123",
            is_staff=False
        )        

        # Creating lookup values
        self.property_type = PropertyType.objects.create(property_type_name="Tudor")
        self.neighborhood = Neighborhood.objects.create(neighborhood_name="Downtown")
        self.property_status = PropertyStatus.objects.create(property_status_name="Available")
        self.changed_status = PropertyStatus.objects.create(property_status_name = "Pending")

        # Build a property
        self.property = Property.objects.create(property_address="123 abc Lane", 
                                                property_price="150000", 
                                                property_type=self.property_type, 
                                                neighborhood=self.neighborhood,
                                                property_status=self.property_status,
                                                property_description="ABCD",
                                                property_bedrooms="1",
                                                property_bathrooms="2",
                                                property_garage_spaces="2",
                                                property_listed_date="2026-12-11"
                                                )

        # Build with Valid Data
        self.valid_data = {"property_address": "123 abc Lane", 
                           "property_price": "150000", 
                            "property_type": self.property_type.pk, 
                            "neighborhood": self.neighborhood.pk,
                            "property_status": self.property_status.pk,
                            "property_description": "ABCD",
                            "property_bedrooms": "1",
                            "property_bathrooms": "2",
                            "property_garage_spaces": "2",
                            "property_listed_date": "2026-12-11"
                            }
        

    def test_staff_can_access(self):
        # Login as staff member
        self.client.force_login(self.staff_user)
        self.assertIn(SESSION_KEY, self.client.session)

        # Save a GET request to /listings/update/<pk>
        manage = self.client.get(f"/listings/update/{self.property.pk}/") 

        # Check contains of manage to /listings/manage/
        self.assertContains(manage, "Update Listing")


    def test_staff_change_status(self):
        # Login as staff member
        self.client.force_login(self.staff_user)
        self.assertIn(SESSION_KEY, self.client.session)

        # Copy valid data listing
        change_listing_status = self.valid_data.copy()
        change_listing_status["property_status"] = self.changed_status.pk

        # Make a POST request to the update URL
        response = self.client.post(f"/listings/update/{self.property.pk}/", change_listing_status)

        # Update DB
        self.property.refresh_from_db()
        
        # Check for success 
        self.assertRedirects(response, "/listings/manage/")
        # Verify DB updated only the property status
        self.assertEqual(self.property.property_status, self.changed_status)
        self.assertEqual(self.property.property_address, "123 abc Lane")


    def test_cant_access_if_not_logged_in(self): # Takes us to django admin login btw
        
        # Leaving this as a user not logged in
        # Save a GET request to /listings/update/<pk>
        manage = self.client.get(f"/listings/update/{self.property.pk}/") 

        # Check for redirect to admin login
        self.assertRedirects(manage, "/admin/login/?next=/listings/update/1/")


    def test_staff_change_status_doesnt_change_other_fields(self):
        # Login as staff member
        self.client.force_login(self.staff_user)
        self.assertIn(SESSION_KEY, self.client.session)

        # Copy valid data listing
        change_listing_status = self.valid_data.copy()
        change_listing_status["property_status"] = self.changed_status.pk

        # Make a POST request to the update URL
        response = self.client.post(f"/listings/update/{self.property.pk}/", change_listing_status)

        # Update DB
        self.property.refresh_from_db()
        
        # Check for success 
        self.assertRedirects(response, "/listings/manage/")

        # Verify DB updated only the property status
        self.assertEqual(self.property.property_status, self.changed_status)
        self.assertEqual(self.property.property_address, "123 abc Lane")
        self.assertEqual(self.property.property_type, self.property_type)
        self.assertEqual(self.property.neighborhood, self.neighborhood)
        self.assertEqual(self.property.property_price, 150000.00)
        self.assertEqual(self.property.property_description, "ABCD")
        self.assertEqual(self.property.property_bedrooms, 1)
        self.assertEqual(self.property.property_bathrooms, 2)
        self.assertEqual(self.property.property_garage_spaces, 2)
        self.assertEqual(self.property.property_listed_date, date(2026, 12, 11))


    def test_update_property_doesnt_exist(self):
        # Login as staff member
        self.client.force_login(self.staff_user)
        self.assertIn(SESSION_KEY, self.client.session)

        # Save a GET request to /listings/update/<pk>
        manage = self.client.get(f"/listings/update/100000/") 

        # Make sure there's a 404 thrown
        self.assertEqual(manage.status_code, 404)



class ViewRealtorProfileTests(TestCase):

    def setUp(self):
        User = get_user_model()
        
        #Creating a staff member
        self.staff_user = User.objects.create_user(
            username="staff_member",
            email="staff@example.com",
            password="password123",
            is_staff=True
        )

        # Profile with Valid Data
        self.valid_profile = {"profile_first_name": "Tyler", 
                            "profile_last_name": "Loede", 
                            "profile_biography": "Just a guy", 
                            "profile_office_address": "123 ABC Lane",
                            "profile_phone": "402-555-1234",
                            "profile_email": "tyler@example.com",
                            "profile_website_url": "www.123.com"
                            }
        

    def test_anyone_can_view(self):
        # No login
        response = self.client.get("/listings/realtor-profile/")
        self.assertContains(response, "Tyler")


    def test_shows_correct_details(self):
        # Login
        self.client.force_login(self.staff_user)

        # Create a profile
        response = self.client.post()
        pass


    def test_if_no_profile_exists(self):
        pass


    def test_picture(self):
        pass


    def test_staff_can_access(self):
        pass


    def test_edit_link_for_staff(self):
        pass


    def test_staff_can_access(self):
        pass
